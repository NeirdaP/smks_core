"""Shapes Module."""
import re
from smks_core.logging import LOGGER, SPACE
# import maya.cmds as mc
import pymel.core as pm
from maya import mel
from smks_core.utils.maya import decorators
from smks_core.utils.maya import naming
from smks_core.utils.maya import exceptions as err
# from smks_core.utils.maya import cmds_compatibility
from smks_core.utils.maya.pymel_tools import get_pm_types
from smks_core.utils.maya.pymel_tools import get_pymel_item
from .xforms import TRANSFORM_TYPES


DEFAULT_MAYA_SHAPE_SUFFIX = 'Shape'
COMPONENT_NAMES = {
    'mesh': 'vtx[*]',
    'lattice': 'pt[*][*][*]',
    'nurbsCurve': 'cv[*]',
    'nurbsSurface': 'cv[*][*]',
    'bezierCurve': 'cv[*]',
}
COMPONENT_TYPES = ('', '')
PM_COMPONENT_TYPES = tuple([
    pm.MeshFace,
    pm.MeshVertex,
    pm.MeshEdge,
    pm.NurbsCurveCV,
    pm.NurbsSurfaceCV,
    pm.LatticePoint,
])


class MayaShapes():
    NURBS_CURVE = 'nurbsCurve'
    NURBS_SURFACE = 'nurbsSurface'
    MESH = 'mesh'
    LATTICE = 'lattice'
    LOCATOR = 'locator'
    CAMERA = 'camera'


DEFORMABLE_TYPES = (MayaShapes.NURBS_CURVE, MayaShapes.NURBS_SURFACE,
                    MayaShapes.MESH, MayaShapes.LATTICE)
PM_DEFORMABLE_TYPES = get_pm_types(DEFORMABLE_TYPES)
SHAPE_TYPES = list(DEFORMABLE_TYPES)
SHAPE_TYPES.extend([MayaShapes.LOCATOR, MayaShapes.CAMERA])

PM_SHAPE_TYPES = get_pm_types(SHAPE_TYPES)


# @cmds_compatibility
def get_shapes(item, noIntermediate=True):
    """
    Return a list with given item's noIntermediate shapes
    If noIntermediate optionnal argument is set to False, intermediaite shapes
    are returned in the list as well.
    """
    # shapes = pm.listRelatives(item, c=True, s=True, fullPath=True)
    # shapes = pm.listRelatives(item, c=True, s=True, fullPath=False)
    item = get_pymel_item(item)
    shapes = item.getShapes(noIntermediate=noIntermediate)
    return shapes


# @cmds_compatibility
def get_shape(item):
    item = get_pymel_item(item)
    try:
        shape = item.getShape()
        if not shape:
            raise AttributeError(
                'item \'{}\' does not have any shape'.format(item))
        return shape
    except AttributeError:
        raise err.NoShapeError(
            'item \'{}\' does not have any shape'.format(item))
    except Exception:
        raise


def get_shapes_from_set(set_name):
    """
    Return a list of the shapes.
    """
    item_type = pm.objectType(set_name)
    if item_type != 'objectSet':
        raise TypeError(
            "Object '{}'  (type: '{}') is not an 'objectSet'!"
            .format(set_name, item_type))

    set_members = pm.sets(set_name, q=True)
    shapes = []
    if set_members:
        for item in set_members:
            shapes.extend(pm.listRelatives(item, ad=True, shape=True))

    LOGGER.debug('shapes:')
    for shape in shapes:
        LOGGER.debug('    - {}'.format(shape))

    return shapes


def get_deformable_items(indent=0):
    """Get Deformable Items."""
    LOGGER.debug('{}Getting deformable_items...'.format(SPACE * indent))
    deformable_items = []
    items = pm.ls(type=DEFORMABLE_TYPES, int=True)
    for item in items:
        LOGGER.debug('{}- {}'.format(SPACE * (indent + 1), item))
        transforms = pm.listRelatives(item, parent=True, fullPath=True)
        if len(transforms) != 1:
            raise IndexError('Unexpected amount of transforms')
        transform = transforms[0]
        if transform not in deformable_items:
            deformable_items.append(transform)
    if not deformable_items:
        LOGGER.debug('{}No deformable item in the scene.'.format(
            SPACE * indent))
    return deformable_items


def get_ghost_shapes(item):
    """Get Ghost Shapes."""
    item = pm.PyNode(item)
    shapes = pm.listRelatives(item, c=True, s=True, fullPath=True)
    if pm.objectType(item) in DEFORMABLE_TYPES:
        shapes = [item]
    LOGGER.debug('shapes: {}'.format(shapes))

    ghost_shapes = []
    for shape in shapes:
        LOGGER.debug('{}- {}'.format(SPACE, shape))
        connections = pm.listConnections(shape)
        if connections:
            LOGGER.debug('{}connections ({}): {}'.format(
                SPACE * 2, len(connections), connections))
            real_connections = []
            for connection in connections:
                if pm.objectType(connection) != 'hyperLayout':
                    real_connections.append(connection)
            LOGGER.debug('{}real_connections ({}): {}'.format(
                SPACE * 2, len(real_connections), real_connections))
            if not real_connections:
                if shape.intermediateObject.get():
                    ghost_shapes.append(shape)
        else:
            if shape.intermediateObject.get():
                ghost_shapes.append(shape)
    if ghost_shapes:
        LOGGER.debug('ghost_shapes:')
        for ghost_shape in ghost_shapes:
            LOGGER.debug('{}- {}'.format(SPACE, ghost_shape))
    else:
        LOGGER.debug('No ghost_shape found.')
    return ghost_shapes


def get_items_ghost_shapes(items=[], indent=0):
    """Get Items Ghost Shapes."""
    LOGGER.debug('{}Getting {} items ghost shapes...'.format(
        SPACE * indent, len(items)))
    items_ghost_shapes = []
    if not items:
        items = get_deformable_items(indent=indent + 1)
        LOGGER.debug(
            'No item provided, using the entire scene ({} deformable items)...'
            .format(len(items)))
        if not items:
            raise RuntimeError('No deformable item found from the scene')
    for item in items:
        LOGGER.debug('{}- {}'.format(SPACE * (indent + 1), item))
        ghost_shapes = get_ghost_shapes(item)
        if ghost_shapes:
            items_ghost_shapes.extend(ghost_shapes)
    LOGGER.debug(
        '{}Found {} ghost shapes from {} items.'.format(
            SPACE * indent, len(items_ghost_shapes), len(items)))
    return items_ghost_shapes


def delete_item_shapes(item):
    if isinstance(item, (list, tuple)):
        raise TypeError('Expected a single item, got {}'.format(type(item)))
    shapes = item.getShapes()
    LOGGER.info('Deleting {} shapes...'.format(len(shapes)))
    pm.delete(shapes)


def delete_items_shapes(items):
    for item in items:
        delete_item_shapes(item)


def delete_items_ghost_shapes(items=[], force_unlock=True, indent=0):
    """Delete Item Ghost Shapes."""
    ghost_shapes = get_items_ghost_shapes(items=items, indent=indent + 1)
    amount = 0
    if ghost_shapes:
        amount = len(ghost_shapes)
        plural = 's' * (amount > 1)
        LOGGER.debug('Deleting {} ghost shape{}...'.format(amount, plural))
        for shape in ghost_shapes:
            LOGGER.debug('{}- {}'.format(SPACE, shape))
            locked = pm.lockNode(shape, query=True)
            if locked and force_unlock:
                pm.lockNode(shape, lock=False)
            pm.delete(shape)
        LOGGER.debug(
            'Successfully deleted {} ghost shape{}.'.format(amount, plural))
    return amount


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
            LOGGER.debug('position: {}'.format(position))
            if c:
                points += ('-p {} {} {} '.format(*position))
            if j:
                joints.append(pm.joint(p=position))
            # pm.delete(clust[0])
        if c:
            LOGGER.debug('points: {}'.format(points))
            out.append(mel.eval(points))
        if j:
            for i in reversed(list(range(1, len(edges)))):
                pm.parent(joints[i], joints[i - 1])
            pm.joint(
                joints[0], e=True, oj='xyz', sao='zup', ch=True, zso=True)
            pm.joint(joints[-1], e=True, o=(0, 0, 0))
            out.append(joints[0])
        pm.select(out)
    else:
        print("Nothing is selected")
    return points


def add_locator_shape(item):
    """Add a locator shape to the given item (should be a transform)."""
    LOGGER.debug("Adding locator shape to item {}...".format(item))
    previous_shapes = pm.listRelatives(item, shapes=True)
    locator = pm.spaceLocator()

    locator_shape = pm.listRelatives(locator, shapes=True)
    new_name = '{}_loc_shape'.format(item)
    locator_shape = pm.rename(locator_shape, new_name)
    LOGGER.debug('locator_shape: {}'.format(locator_shape))
    pm.parent(locator_shape, item, r=True, s=True)

    # Delete locator transform
    pm.delete(locator)
    return True


@decorators.undoable
def add_locator_shape_to_items(items=None):
    """If no items are provided, then the current selection will be used."""
    if not items:
        items = pm.ls(sl=True)

    for item in items:
        add_locator_shape(item)
    pm.select(items, replace=True)
    return True


def get_geometry_nearest_uv(input_geometry, item_ref_position):
    """Get geometry nearest UV."""
    # Get input_surface's shape (taking only shape 0, ignoring every other
    # potential shape)
    if pm.objectType(input_geometry) == 'transform':
        input_shape = pm.listRelatives(input_geometry, shapes=True)[0]
    else:
        input_shape = input_geometry
    shape_type = pm.objectType(input_shape)
    LOGGER.debug('shape_type: {}'.format(shape_type))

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
    LOGGER.debug('input_world_position: {}'.format(input_world_position))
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

    # Return the output UV values
    LOGGER.debug('UV output: {}'.format(output))
    return output


def set_smooth_level(shape, smooth_level):
    """Set smooth level."""
    sub_shapes = pm.ls(shape, sn=True)
    for sub_shape in sub_shapes:
        if pm.objExists(sub_shape):
            if smooth_level > 3:
                LOGGER.debug(
                    "{}Warning: Smooth level is too high, clamping to 3"
                    .format(SPACE * 4))
                smooth_level = 3

            LOGGER.debug("{}sub_shape: '{}'".format(SPACE * 3, sub_shape))
            LOGGER.debug("{}smooth_level: {}".format(SPACE * 3, smooth_level))

            # mc.setAttr('{}.smoothLevel'.format(sub_shape, smooth_level))
            sub_shape.smoothLevel.set(smooth_level)
            # cmds.setAttr(sub_shape+'.useSmoothPreviewForRender', 0)


def optimize_smooth(items):
    """Optimize smooth."""
    if items:
        for item in items:
            shapes = []
            if pm.objectType(item) == "transform":
                LOGGER.debug(
                    "{}Getting '{}' 's shapes...".format(SPACE * 4, item))
                shapes = pm.listRelatives(item, c=True, s=True)
            else:
                shapes = items

            LOGGER.debug("shapes: ".format(SPACE * 3))
            for shape in shapes:
                LOGGER.debug('{}- {}'.format(SPACE * 4, shape))

            if shapes:
                for shape in shapes:
                    if pm.objectType(shape) == "mesh":
                        LOGGER.debug(
                            "{}optimizing shape '{}'..."
                            .format(SPACE * 6, shape))
                        set_smooth_level(shape, 1)
    else:
        LOGGER.debug('{}No item given.'.format(SPACE * 6))


def get_shape_atomic_components(shape):
    """Get Shape Atomic Componnet."""

    if not naming.check_homonyms(shape):
        return []

    component_name = COMPONENT_NAMES.get(pm.objectType(shape))
    LOGGER.debug('component_name: {}'.format(component_name))
    if not component_name:
        raise TypeError(
            'No component_name could be found for pm.objectType(shape) {}'
            .format(pm.objectType(shape)))

    pattern = '{}.{}'.format(shape, component_name)
    LOGGER.debug('pattern: {}'.format(pattern))

    atomic_components = pm.ls(pattern, fl=True)
    LOGGER.debug('atomic_components: {}'.format(atomic_components))
    return atomic_components


def get_atomic_components(items):
    """
    Get Atomic Components.

    returns a list of atomic components:
        - vertices (mesh),
        - lattice points (lattice),
        - control vert (nurbs)
    from selected items (which can be components or objects)
    """
    if not isinstance(items, (list, tuple)):
        raise TypeError(
            'Expected an items input of type (list, tuple), got: {}'.format(
                type(items)))
    # Convert Items into vertices
    stored_selection = pm.ls(sl=True)

    if not items:
        raise RuntimeError('No items provided to get atomic components from.')
    LOGGER.debug('items: {} ({})'.format(items, type(items)))

    plural = 's' if len(items) > 1 else ''
    import logging
    LOGGER.setLevel(logging.DEBUG)
    # LOGGER.debug('Getting atomic_components on {} item{}...'.format(
    #     len(items), plural))
    atomic_components = []
    for item in items:
        item = str(item)
        LOGGER.debug('{}item: {}'.format(SPACE, item))
        if '.' in item:
            LOGGER.debug(
                '{}item is identified as a component of type {}.'.format(
                    SPACE * 2, type(item)))
            pm.select(item, replace=True)
            LOGGER.debug('{}Looking for edges and faces in items...'.format(
                SPACE * 3))
            if '.e' in item or '.f' in item:
                mel.eval('ConvertSelectionToVertices;')
            atomic_components.extend(pm.ls(sl=True, fl=True))
            pm.select(clear=True)
        else:
            LOGGER.debug('{}Getting item type...'.format(SPACE * 2))
            item_type = pm.objectType(item)
            LOGGER.debug('{}item_type: {}'.format(SPACE * 3, item_type))
            if item_type in TRANSFORM_TYPES:
                LOGGER.debug(
                    '{}item is of a transform type! Listing its shapes...'
                        .format(SPACE * 4))
                shapes = pm.listRelatives(
                    item, shapes=True, fullPath=True, noIntermediate=True)
                if not shapes:
                    LOGGER.debug(
                        '{}No shape found.'.format(SPACE * 5))
                else:
                    LOGGER.debug('{}Found {} shape on item'.format(
                        SPACE * 5, len(shapes)))
                    for shape in shapes:
                        if pm.objectType(shape) == 'locator':
                            atomic_components.append(item)
                        else:
                            atomic_components.extend(
                                get_shape_atomic_components(shape))
            else:
                LOGGER.debug(
                    '{}item is of a deformable type! getting its components...'
                        .format(SPACE * 4))
                atomic_components.extend(get_shape_atomic_components(item))

    LOGGER.debug('{}atomic_components ({}):'.format(
        SPACE, len(atomic_components)))
    # for component in atomic_components:
    #     LOGGER.debug('{}- {}'.format(SPACE * 2, component))

    # Remove duplicates
    # atomic_components_set = set(atomic_components)
    # atomic_components_set = frozenset(atomic_components)
    # atomic_components_list = list(atomic_components_set)

    atomic_components_list = []
    for component in atomic_components:
        if component not in atomic_components_list:
            # LOGGER.info(
            #     'component {} is not in atomic_components_list ({}) '
            #     'yet.'.format(component, atomic_components_list))
            atomic_components_list.append(component)
        else:
            LOGGER.info(
                'component {} already is in atomic_components_list ({})'
                .format(component, atomic_components_list))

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


def rotate_shapes(item, rotation=(0, 0, 0)):
    """Rotate Shapes."""
    components = get_atomic_components([item])
    pm.xform(components, rotation=rotation)


def scale_shapes(item, scale=(1, 1, 1)):
    """Scale Shapes."""
    if not pm.objExists(item):
        raise RuntimeError("Given item {} doesn't exist".format(item))
    components = get_atomic_components([item])
    pm.select(clear=True)
    sx, sy, sz = scale
    LOGGER.debug('sx: {}'.format(sx))
    LOGGER.debug('sy: {}'.format(sy))
    LOGGER.debug('sz: {}'.format(sz))
    pm.scale(components, scale)
    # mc.scale(components, scale)


def get_intermediate_state(shape):
    return shape.intermediateObject.get()


# @cmds_compatibility
def get_children_shapes(items=None):
    """
    :return: given items' shapes and transforms
    :rtype: list
    """
    if items is None:
        items = pm.ls(selection=True)
    else:
        items = [get_pymel_item(item) for item in items]
    items += pm.listRelatives(
        items, allDescendents=True, path=True, fullPath=True)
    items = pm.ls(items, shapes=True, transforms=True)
    return items


def is_mesh(item, indent=0):
    LOGGER.info('{}Checking if item \'{}\' is a Mesh...'.format(
        SPACE * (0 + indent), item.type()))

    if item is None:
        LOGGER.warning(
            '{}Given item is \'{}\'.'.format(SPACE * (1 + indent), item))
        return False
    elif isinstance(item, pm.nt.Mesh):
        LOGGER.info('{}It is a {}!'.format(SPACE * (1 + indent), item.type()))
        return True
    elif isinstance(item, (pm.nt.Transform, pm.nt.Joint)):
        LOGGER.info('{}It is a {}: Looking for shapes...'.format(
            SPACE * (1 + indent), item.type()))
        shapes = item.getShapes(noIntermediate=True)
        LOGGER.info('{}shapes: {}'.format(
            SPACE * (2 + indent), shapes if shapes else ''))
        for shape in shapes:
            LOGGER.info('{}- {}'.format(SPACE * (3 + indent), shape))
            if isinstance(shape, pm.nt.Mesh):
                LOGGER.info('{}item {} is a {}!'.format(
                    SPACE * (4 + indent), shape.type(), item.type()))
                return True
    else:
        LOGGER.info('{}It is not a Mesh but a {} node.'.format(
            SPACE * (1 * indent), item.type()))

        return False
