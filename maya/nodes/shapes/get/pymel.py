import re
from typing import List

from maya import mel
from pymel import core as pm
from pymel.core import PyNode
from pymel.core.nodetypes import Shape, Transform

from smks_core.exceptions import NoShapeError
from smks_core.logging import LOGGER
from smks_core.maya.exceptions import MayaNodeTypeError
from smks_core.maya.naming import check_homonyms
from smks_core.maya.nodes.types.tools import object_type
from smks_core.maya.nodes.xforms.enums import MayaXform

from smks_core.maya.pymel.virtual_instances.get import get_pymel_item

from smks_core.maya.nodes.shapes.constants import (DEFORMABLE_TYPES,
                                                   COMPONENT_NAMES,
                                                   PM_DEFORMABLE_TYPES,
                                                   SHAPE_TYPES)
from smks_core.maya.nodes.xforms.cmds import TRANSFORM_TYPES
from smks_core.python.object_types import check_type


def get_shapes(item: PyNode, no_intermediate: bool=True) -> List[Shape]:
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


def get_shapes_from_set(set_name) -> List[Shape]:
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


def get_deformable_items() -> List[Transform]:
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


def get_ghost_shapes(item: str) -> List[PyNode]:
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


def get_geometry_nearest_uv(input_geometry, item_ref_position):
    """Get geometry nearest UV."""
    # Get input_surface's shape (taking only shape 0, ignoring every other
    # potential shape)
    if pm.objectType(input_geometry) == 'transform':
        input_shape = pm.listRelatives(input_geometry, shapes=True)[0]
    else:
        input_shape = input_geometry
    shape_type = pm.objectType(input_shape)

    # Create a closestPointOn'Geometry' node
    node_name = {
        'nurbsSurface': (
            'closestPointOnSurface', 'worldSpace[0]', 'inputSurface'),
        'loft': ('closestPointOnSurface', 'outputSurface', 'inputSurface'),
        'mesh': ('closestPointOnMesh', 'worldMesh[0]', 'inMesh')}
    node_type, output_attr_name, input_attr_name = node_name.get(shape_type)
    closest_point_node = pm.createNode(
        node_type, name='_'.join([input_shape, node_type]))
    shape_output_attr = '.'.join([input_shape, output_attr_name])
    input_geo_attr = '.'.join([closest_point_node, input_attr_name])

    # Connect input_position into closestPointOnSurface node inPosition attr
    input_world_position = pm.xform(
        item_ref_position, query=True, ws=True, t=True)
    closest_point_node.inPosition.set(*input_world_position)

    # Connect input_surface into closestPointOnSurface node inputSurface attr
    pm.connectAttr(shape_output_attr, input_geo_attr, force=True)

    # Get The UV Values
    # output_u = mc.getAttr('{}.parameterU'.format(closest_point_node))
    # output_v = mc.getAttr('{}.parameterV'.format(closest_point_node))
    output = (
        closest_point_node.parameterU.get(),
        closest_point_node.parameterV.get())

    # Delete the closestPointOnSurface node
    pm.select(clear=True)
    pm.delete(closest_point_node)

    return output


def get_shape_atomic_components(shape: Shape):
    """Get Shape Atomic Component."""

    if not check_homonyms(shape):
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


def get_atomic_components(items: List) -> List:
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
                LOGGER.info(f'shapes: {shapes}')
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


def get_pymel_deformable(input_arg):
    """
    Get a pymel instance from input_arg (is not already one) and check if its
    shapes are of any deformable type. If so, return the pymel instance.
    Args:
        input_arg (str, pm.Transform, pm.Joint): str name or pymel
        instance of a transform node with at least one deformable shape.

    Returns (pm.Transform, pm.Joint):
        transform or joint node (depending on input_arg) with at least one
        deformable shape child.

    Raises:
        TypeError: if given input_arg has no deformable shape child.
    """
    item = get_pymel_item(input_arg)
    for shape in item.getShapes():
        if isinstance(shape, PM_DEFORMABLE_TYPES):
            return item
    raise TypeError(f'Expected a deformable item of type '
                    f'{PM_DEFORMABLE_TYPES}, got: {item} of type: '
                    f'{type(item)}.')


def get_intermediate_state(shape) -> int:
    return shape.intermediateObject.get()


def get_children_shapes(items=None) -> List[Shape]:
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
