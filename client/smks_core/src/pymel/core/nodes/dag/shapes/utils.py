# Standard Libraries
from __future__ import annotations
import re

# Maya
from maya import cmds, mel

# Pymel
from pymel import core as pm
from pymel.core import PyNode
from pymel.core.nodetypes import Shape, Transform, Joint

# Core - Utils
from smks_core.src.smks_utils.logging import LOGGER
from smks_core.src.smks_utils.maths import Vector3
from smks_core.src.smks_utils.python import check_type

from smks_core.src.exceptions import (NoComponentsShapeError, NoShapeError,
                                      TooManyShapesError)

# Core - Maya
from smks_core.src.maya.core.decorators import undoable
from smks_core.src.maya.core.file_utils import export_item
from smks_core.src.maya.core.nodes.dag.shapes.color_utils import (
    set_color_index)
from smks_core.src.maya.core.nodes.dag.shapes.constants import (
    DEFORMABLE_TYPES,
    COMPONENT_NAMES,
    SHAPE_TYPES)
from smks_core.src.maya.core.nodes.dag.shapes.convert_geometries import (
    convert_poly_to_nurbs)
from smks_core.src.maya.core.nodes.dag.shapes.nurbs_curves.presets.constants\
    import AXIS_TO_ROTATION_DICT, DEFAULT_ORIENTATION
from smks_core.src.maya.core.nodes.dag.shapes.uvs import (
    get_destination_shapes_dict)
from smks_core.src.maya.core.nodes.exceptions import MayaNodeTypeError
from smks_core.src.maya.core.nodes.naming.homonyms import check_homonyms
from smks_core.src.maya.core.nodes.type_utils import get_node_type
from smks_core.src.maya.core.nodes.dag.transforms.enums import MayaXform

# Core - Pipe
from smks_core.src.pipe import CLEAN_BACKUP_GRP

# Core - Pymel
from smks_core.src.pymel.core.nodes.dg.utils import assign_shader
from smks_core.src.pymel.core.nodes.shader_utils import get_assigned_shaders
from smks_core.src.pymel.core.virtual_instances.utils import get_pymel_item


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
            if get_node_type(item) in MayaXform:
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


@undoable
def clean_item(item: str, obj_export=True, backup_grp_name=CLEAN_BACKUP_GRP):
    """
    Clean given item by exporting it as an obj file, re-importing it and
    re-applying its shaders.
    """
    cmds.makeIdentity(item, apply=True, t=True, r=True, s=True, n=False,
                     pn=True)
    cmds.delete(item, ch=True)

    items = cmds.ls(item, long=False)
    if not items:
        raise RuntimeError(f'No item named "{item}" exists in the scene.')
    if len(items) > 1:
        raise RuntimeError(f'More than 1 item is named "{item}" in the scene.')

    # get shader
    assigned_shaders = []
    for shape in cmds.listRelatives(item, shapes=True, noIntermediate=True) or []:
        shaders = get_assigned_shaders(shape)
        if shaders:
            assigned_shaders.extend(shaders)
    LOGGER.info(f'assigned_shaders: {assigned_shaders}')

    assigned_shaders = list(set(assigned_shaders))

    assigned_shader = None
    if assigned_shaders:
        if len(assigned_shaders) > 1:
            raise RuntimeError(f'More than one ({len(assigned_shaders)}) '
                               f'shaders are connected to item : {item}.')
        assigned_shader = assigned_shaders[0]
    # Store item_nice name, getting rid of Maya invalid caracters
    if obj_export:
        export_item(item, backup_grp_name)

    if assigned_shader:
        # shader_type = assigned_shader.type()  # Pymel
        shader_type = cmds.objectType(assigned_shader)
        assign_shader([item], shader_type, assigned_shader, use_existing=True)


def mirror_nurbs_curve(source_shape, dest_shape):
    source_points = pm.ls(f'{source_shape}.cv[*]', fl=True)
    dest_points = pm.ls(f'{dest_shape}.cv[*]', fl=True)

    pm.connectAttr(source_shape.worldSpace[0], dest_shape.create,
                   force=True)
    for source_cv, dest_cv in zip(source_points, dest_points):
        position = source_cv.getPosition(space="world")
        mirror_vector = [-1, 1, 1]
        mirror_position = [a * b for a, b in zip(position, mirror_vector)]
        dest_cv.setPosition(mirror_position, space="world")
    pm.refresh()
    pm.disconnectAttr(source_shape.worldSpace[0], dest_shape.create)


def set_smooth_level(shape, smooth_level):
    """Set smooth level."""
    sub_shapes = pm.ls(shape, sn=True)
    for sub_shape in sub_shapes:
        if pm.objExists(sub_shape):
            if smooth_level > 3:
                smooth_level = 3

            # cmds.setAttr('{}.smoothLevel'.format(sub_shape, smooth_level))
            sub_shape.smoothLevel.set(smooth_level)
            # cmds.setAttr(sub_shape+'.useSmoothPreviewForRender', 0)


def optimize_smooth(items):
    """Optimize smooth."""
    if items:
        for item in items:
            shapes = []
            if pm.objectType(item) == "transform":
                shapes = pm.listRelatives(item, c=True, s=True)
            else:
                shapes = items

            if shapes:
                for shape in shapes:
                    if pm.objectType(shape) == "mesh":
                        set_smooth_level(shape, 1)


def add_locator_shape(item):
    """Add a locator shape to the given item (should be a transform)."""
    previous_shapes = pm.listRelatives(item, shapes=True)
    locator = pm.spaceLocator()

    locator_shape = pm.listRelatives(locator, shapes=True)
    new_name = '{}_loc_shape'.format(item)
    locator_shape = pm.rename(locator_shape, new_name)
    pm.parent(locator_shape, item, r=True, s=True)

    # Delete locator transform
    pm.delete(locator)
    return True


@undoable
def add_locator_shape_to_items(items=None):
    """If no items are provided, then the current selection will be used."""
    if not items:
        items = pm.ls(sl=True)

    for item in items:
        add_locator_shape(item)
    pm.select(items, replace=True)
    return True
