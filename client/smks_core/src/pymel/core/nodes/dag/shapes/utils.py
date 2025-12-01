import re

from maya import cmds, mel
from pymel import core as pm
from pymel.core import PyNode
from pymel.core.nodetypes import Shape, Transform, Joint

from smks_core.src.exceptions import (NoComponentsShapeError, NoShapeError,
                                      TooManyShapesError)
from smks_core.src.maya.core.nodes.create import (get_shapes_from_transform,
                                                  parent_shapes_to_transform,
                                                  delete_tmp_transform)

from smks_core.src.maya.core.nodes.dag.shapes.colors.utils import (set_color_index,
                                                                   set_color)
from smks_core.src.maya.core.nodes.dag.shapes.constants import (DEFAULT_LINE_WIDTH,
                                                                DEFORMABLE_TYPES,
                                                                COMPONENT_NAMES,
                                                                SHAPE_TYPES)
from smks_core.src.maya.core.nodes.dag.shapes.convert_geometries import (
    convert_poly_to_nurbs)
from smks_core.src.maya.core.nodes.dag.shapes.nurbs_curves.presets.constants import(
    AXIS_TO_ROTATION_DICT, DEFAULT_ORIENTATION)
from smks_core.src.maya.core.nodes.dag.shapes.uvs import get_destination_shapes_dict
from smks_core.src.maya.core.nodes.exceptions import MayaNodeTypeError
from smks_core.src.maya.core.nodes.naming.homonyms import check_homonyms
from smks_core.src.maya.core.nodes.naming.utils import resolve_shape_name
from smks_core.src.maya.core.nodes.rigging.tools import object_type
from smks_core.src.maya.core.nodes.xforms.constants import (
    DEFAULT_SCALE, DEFAULT_ALWAYS_DRAW_ON_TOP_STATE)
from smks_core.src.maya.core.nodes.xforms.enums import MayaXform
from smks_core.src.maya.rigging.constants import DEFAULT_AIM_AXIS
from smks_core.src.pymel.core.virtual_instances.utils import get_pymel_item
from smks_core.src.smks_utils.colors import Color
from smks_core.src.smks_utils.logging import LOGGER
from smks_core.src.smks_utils.maths import Vector3
from smks_core.src.smks_utils.python import check_type


def set_shape_color_from_list(ref_shape: Shape, i: int,
                              color_indexes: list[int]):
    if i in range(len(color_indexes)):
        color_index = color_indexes[i]
    else:
        color_index = color_indexes[-1]
    set_color_index(f'{ref_shape}', color_index)


def set_shape_nice_name(ref_shape, item):
    transform = item.split('|')[-1]
    nice_name = f'{transform}Shape'
    ref_shape = pm.rename(ref_shape, f'{nice_name}#')
    return ref_shape


def create_curve_shape(shape_dict: dict,
                       transform: str,
                       shape_direction=DEFAULT_AIM_AXIS,
                       scale=DEFAULT_SCALE,
                       name: str='new_curve#',
                       always_on_top: bool=DEFAULT_ALWAYS_DRAW_ON_TOP_STATE,
                       line_width: float=DEFAULT_LINE_WIDTH,
                       dry: bool=False) -> str:
    """
    Create a curve shape
    Args:
        shape_dict:
        transform:
        shape_direction:
        scale:
        name:
        always_on_top:
        line_width:
        dry:

    Returns:
    """
    shape_name = resolve_shape_name(name)

    if dry:
        maya_shapes = cmds.ls(shape_name)
        assert not maya_shapes, (f'Expected no shape in dry mode, '
                                 f'found an existing shape: {shape_name=}.')
        return shape_name

    _line_width = shape_dict.pop('lineWidth', None)  # remove lindWidth data
    override_color = shape_dict.pop('overrideColor', None)
    override_color_rgb = shape_dict.pop('overrideColorRGB', None)
    override_rgb_colors = shape_dict.pop('overrideRGBColors', None)
    override_enabled = shape_dict.pop('overrideEnabled', None)

    tmp_transform_name = cmds.curve(name=f'{name}_tmp', **shape_dict)
    set_lib_curve_direction(tmp_transform_name, shape_direction)
    scale_shapes(tmp_transform_name, scale)
    tmp_shapes = get_shapes_from_transform(tmp_transform_name)

    shapes = parent_shapes_to_transform(tmp_shapes, transform)
    LOGGER.info(f'{shapes=}')

    delete_tmp_transform(tmp_transform_name)

    assert len(shapes) == 1
    shape = shapes[0]

    if override_color:
        set_color(shape, override_color)
    if override_color_rgb:
        set_color(shape, Color(*override_color_rgb))
    if always_on_top:
        cmds.setAttr(f'{shape}.alwaysDrawOnTop', always_on_top)
    if line_width is not None:
        cmds.setAttr(f'{shape}.lineWidth', line_width)

    LOGGER.info(f'Renaming {shape=} into {shape_name=}...')
    return cmds.rename(shape, shape_name)  # return renamed shape.


def get_shapes_from_set(set_name) -> list[Shape]:
    """
    Return a list of the shapes.
    """
    item_type = pm.objectType(set_name)
    if item_type != 'objectSet':
        raise TypeError(f'Object \'{set_name}\'  (type: \'{item_type}\') '
                        f'is not an \'objectSet\'!')

    set_members = pm.sets(set_name, q=True)
    shapes = []
    if set_members:
        for item in set_members:
            shapes.extend(pm.listRelatives(item, ad=True, shape=True))

    return shapes


def get_deformable_items() -> list[Transform]:
    """Get a list of transforms that have a deformable shape."""
    deformable_items = []
    items = pm.ls(type=DEFORMABLE_TYPES, long=True)
    for item in items:
        transforms = pm.listRelatives(item, parent=True, fullPath=True)
        if len(transforms) != 1:
            raise IndexError('Unexpected amount of transforms')
        transform = transforms[0]
        if transform not in deformable_items:
            deformable_items.append(transform)
    return deformable_items


def get_ghost_shapes(item: str) -> list[PyNode]:
    """Get Ghost Shapes."""
    assert not isinstance(item, (list, tuple))
    item = pm.PyNode(item)
    shapes = pm.listRelatives(item, c=True, s=True, fullPath=True)
    if pm.objectType(item) in DEFORMABLE_TYPES:
        shapes = [item]

    ghost_shapes = []
    for shape in shapes:
        connections = pm.listConnections(shape)
        if connections:
            real_connections = []
            for connection in connections:
                if pm.objectType(connection) != 'hyperLayout':
                    real_connections.append(connection)
            if not real_connections:
                if shape.intermediateObject.get():
                    ghost_shapes.append(shape)
        else:
            if shape.intermediateObject.get():
                ghost_shapes.append(shape)
    return ghost_shapes


def get_items_ghost_shapes(items: list=None):
    """Get Items Ghost Shapes."""
    items_ghost_shapes = []
    if not items:
        items = get_deformable_items()
        if not items:
            raise RuntimeError('No deformable item found from the scene')
    for item in items:
        ghost_shapes = get_ghost_shapes(item)
        if ghost_shapes:
            items_ghost_shapes.extend(ghost_shapes)
    return items_ghost_shapes


def get_ring_centers(c=True, j=True):
    """Get Ring Centers."""
    points = 'curve -d 1 '
    sel = pm.ls(os=True, fl=True)
    ob = pm.ls(o=True, sl=True)
    num = []
    out = []
    edges = []
    joints = []
    for one in sel:
        strip = re.search(r"\[([0-9]+)\]", str(one))
        num.append(strip.group(1))
    size = len(num)
    if size:
        if size == 1:
            edges = pm.polySelect(edgeRing=(int(num[0])), ns=True)
        if size == 2:
            edges = pm.polySelect(
                edgeRingPath=(int(num[0]), int(num[1])), ns=True)
        if size > 2:
            edges = num
        for one in edges:
            pm.select(ob)
            pm.polySelect(elb=int(one))
            clust = pm.cluster(n='poo#')
            pm.select(clear=True)
            # posi = pm.getAttr(clust[0] + 'HandleShape.origin')
            posi = clust[0].HandleShape.origin.get()
            position = (posi[0][0], posi[0][1], posi[0][2])
            if c:
                points += ('-p {} {} {} '.format(*position))
            if j:
                joints.append(pm.joint(p=position))
            # pm.delete(clust[0])
        if c:
            out.append(mel.eval(points))
        if j:
            for i in reversed(list(range(1, len(edges)))):
                pm.parent(joints[i], joints[i - 1])
            pm.joint(joints[0], e=True, oj='xyz', sao='zup', ch=True,
                     zso=True)
            pm.joint(joints[-1], e=True, o=(0, 0, 0))
            out.append(joints[0])
        pm.select(out)
    else:
        print("Nothing is selected")
    return points


def get_shape_atomic_components(shape: Shape):
    """Get Shape Atomic Component."""

    if not check_homonyms(f'{shape}'):
        return []

    object_type = pm.objectType(shape)
    if not object_type in DEFORMABLE_TYPES:
        raise MayaNodeTypeError(f'Expected a shape of type {Shape}, got: '
                                f'{shape} of type: {object_type}.')
    component_name = COMPONENT_NAMES.get(object_type)
    if not component_name:
        raise TypeError(f'No component_name could be found for object_type: '
                        f'{object_type}')

    pattern = f'{shape}.{component_name}'

    atomic_components = pm.ls(pattern, fl=True)
    return atomic_components


def get_atomic_components(items: list) -> list:
    """
    Get Atomic Components.

    returns a list of atomic components:
        - vertices (mesh),
        - lattice points (lattice),
        - control vert (nurbs)
    from selected items (which can be components or objects)
    """
    check_type(items, (list, tuple), 'items')
    # Convert Items into vertices
    stored_selection = pm.ls(sl=True)

    if not items:
        raise RuntimeError('No items provided to get atomic components from.')

    plural = 's' if len(items) > 1 else ''
    import logging
    atomic_components = []
    for item in items:
        item = str(item)
        if '.' in item:
            pm.select(item, replace=True)
            if '.e' in item or '.f' in item:
                mel.eval('ConvertSelectionToVertices;')
            atomic_components.extend(pm.ls(sl=True, fl=True))
            pm.select(clear=True)
        else:
            # item_type = pm.objectType(item)
            if object_type(item) in MayaXform:
                shapes = pm.listRelatives(
                    item, shapes=True, fullPath=True, noIntermediate=True)
                for shape in shapes:
                    shape_type = pm.objectType(shape)
                    if not shape_type in SHAPE_TYPES:
                        raise MayaNodeTypeError('Expected shape type of '
                                                f'type: {SHAPE_TYPES}, '
                                                f'got: {shape_type}.')
                    if shape_type == 'locator':
                        atomic_components.append(item)
                    else:
                        atomic_components.extend(
                            get_shape_atomic_components(shape))
            else:
                atomic_components.extend(get_shape_atomic_components(item))

    atomic_components_list = []
    for component in atomic_components:
        if component not in atomic_components_list:
            atomic_components_list.append(component)

    # LOGGER.debug('{}atomic_components_list ({}):'.format(
    #     SPACE, len(atomic_components_list)))
    # for component in atomic_components_list:
    #     LOGGER.debug('{}- {}'.format(SPACE * 2, component))
    #
    # atomic_components_list = list(set(atomic_components))
    #
    # LOGGER.debug('{}atomic_components_list ({}):'.format(
    #     SPACE, len(atomic_components_list)))
    # for component in atomic_components_list:
    #     LOGGER.debug('{}- {}'.format(SPACE * 2, component))

    pm.select(stored_selection, replace=True)
    LOGGER.setLevel(logging.INFO)
    return atomic_components


def get_intermediate_state(shape) -> int:
    return shape.intermediateObject.get()


def get_poly_intersect_curve(poly1, poly2):
    if pm.objExists(poly1) == 0:
        raise NameError("Given poly1 '{}' doesn't exist.".format(poly1))
    if pm.objExists(poly2) == 0:
        raise NameError("Given poly1 '{}' doesn't exist.".format(poly2))

    nurbs_surfaces1 = convert_poly_to_nurbs(poly1)
    nurbs_surfaces2 = convert_poly_to_nurbs(poly2)

    print("nurbs_surfaces1: {}".format(nurbs_surfaces1))
    print("nurbs_surfaces2: {}".format(nurbs_surfaces2))

    for nurbs_surf1, nurbs_surf2 in zip(nurbs_surfaces1, nurbs_surfaces2):
        print("nurbs_surf1: {}".format(nurbs_surf1))
        print("nurbs_surf2: {}".format(nurbs_surf2))
        intersect_surface_node = pm.createNode('intersectSurface')

        # subdToNurbsShape1_Shape10.worldSpace[0] intersectSurface1.inputSurface1
        for couple in [(nurbs_surf1, nurbs_surf2)]:
            pass
        attr1 = '{}.worldSpace[0]'.format(nurbs_surf1)
        attr2 = '{}.inputSurface1'.format(intersect_surface_node)
        pm.connectAttr(intersect_surface_node.input_surface1)

    intersect_curve = ''
    print("intersect_curve: {}".format(intersect_curve))


def rotate_shapes(item, rotation: Vector3=(0, 0, 0)):
    """Rotate Shapes."""
    components = get_atomic_components([item])
    pm.xform(components, rotation=rotation)


def scale_shapes(item: str | Transform | Joint, scale: Vector3=(1, 1, 1)):
    """Scale Shapes."""
    if not pm.objExists(item):
        raise RuntimeError(f"Given item {item} doesn't exist")
    components = get_atomic_components([item])
    pm.select(clear=True)
    sx, sy, sz = scale
    pm.scale(components, scale)


def check_shape_has_components(shape):
    """Check if given shape has components to detect empty shapes."""
    if not get_shape_atomic_components(shape):
        raise NoComponentsShapeError(f"shape '{shape}' has no "
                                                f"components.")


def check_destination_shapes(dest_msh):
    dest_shapes = get_destination_shapes_dict(dest_msh)
    dest_shape_orig = dest_shapes.get('orig', [])
    if not dest_shape_orig and not dest_shapes.get('deformed', []):
        raise NoShapeError(
            'No destination shape found from item {}.'.format(dest_msh))
    if len(dest_shape_orig) > 1:
        raise TooManyShapesError(
            'More than one destination shape found for {}'.format(dest_msh),
            shapes=dest_shape_orig)
    for shape_type in ('orig', 'deformed'):
        shapes = dest_shapes.get(shape_type, [])
        for shape in shapes:
            check_shape_has_components(shape)


def delete_items_ghost_shapes(items: list=None, force_unlock=True):
    """Delete Item Ghost Shapes."""
    ghost_shapes = get_items_ghost_shapes(items)
    amount = 0
    if ghost_shapes:
        amount = len(ghost_shapes)
        plural = 's' * (amount > 1)
        for shape in ghost_shapes:
            locked = pm.lockNode(shape, query=True)
            if locked and force_unlock:
                pm.lockNode(shape, lock=False)
            pm.delete(shape)
    return amount


def set_shape_scale(ref_shape, scale, allow_rescale=True):
    if allow_rescale:
        scale_shapes(ref_shape, scale=scale)


def set_lib_curve_direction(transform: str, direction):
    """Set lib curve direction."""
    assert cmds.objectType(transform) in (MayaXform.TRANSFORM.value,
                                          MayaXform.JOINT.value)
    LOGGER.debug(f'direction: {direction}')
    rotation_dict = AXIS_TO_ROTATION_DICT
    LOGGER.debug(f'rotation_dict: {rotation_dict}')
    rotation = AXIS_TO_ROTATION_DICT.get(tuple(direction), DEFAULT_ORIENTATION)
    LOGGER.debug(f'Rotating shapes of rotation value: {rotation} ...')
    rotate_shapes(item=transform, rotation=rotation)


def get_shapes(item: PyNode, no_intermediate: bool=True) -> list[Shape]:
    """
    Return a list with given item's noIntermediate shapes
    If noIntermediate optional argument is set to False, intermediate shapes
    are returned in the list as well.
    """
    # shapes = pm.listRelatives(item, c=True, s=True, fullPath=True)
    # shapes = pm.listRelatives(item, c=True, s=True, fullPath=False)
    item = get_pymel_item(item)
    return item.getShapes(noIntermediate=no_intermediate)


def get_shape(item):
    """

    Args:
        item:

    Returns:

    Raises:
        NoShapeError: if given item has no shape.

    """
    item = get_pymel_item(item)
    try:
        shape = item.getShape()
        if not shape:
            raise AttributeError(f'item \'{item}\' does not have any shape')
        return shape
    except AttributeError:
        raise NoShapeError(f'item \'{item}\' does not have any shape')


def get_children_shapes(items=None) -> list[Shape]:
    """
    :return: given items' shapes and transforms
    :rtype: list
    """
    if items is None:
        items = pm.ls(selection=True)
    else:
        items = [get_pymel_item(item) for item in items]
    items += pm.listRelatives(items, allDescendents=True, path=True,
                              fullPath=True)
    items = pm.ls(items, shapes=True, transforms=True)
    return items


def scale_items_shapes(items, scale: Vector3):
    for item in items:
        scale_shapes(item, scale=scale)
