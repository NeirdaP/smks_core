from maya import cmds

# Pymel
import pymel.core as pm


# Core - Utils
from smks_core.src.smks_utils.logging import LOGGER, SPACE, Indent

# Core - Maya
from smks_core.src.maya.decorators import undoable


BLENDSHAPE_TYPES = ('blendShape', 'DPK_bcs')


def get_scene_bs_nodes(indent=0):
    bs_nodes = []
    for _type in BLENDSHAPE_TYPES:
        try:
            bs_nodes += cmds.ls(typ=_type)
        except Exception as e:
            LOGGER.debug(e)
    LOGGER.debug('{}{} bs_nodes were found in the scene.'.format(
        SPACE * (indent), len(bs_nodes)))
    return bs_nodes


def get_blendshapes_nodes_from_item(item):
    """Return a list of blendshape nodes affecting given item."""
    LOGGER.info("Getting blendshape nodes from item '{}'...".format(item))

    # Get Shapes
    shapes = pm.listRelatives(item, shapes=True, fullPath=True)
    if not shapes:
        LOGGER.error("Given item has no shape")
        return []
    LOGGER.info('shapes {}'.format(len(shapes)))

    # Get Connections
    connections = []
    for shape in shapes:
        shape_connections = pm.listConnections(shape)
        if shape_connections:
            connections.extend(shape_connections)

    if not connections:
        LOGGER.error("Given item has no connections")
        return []
    else:
        LOGGER.info('connections {}'.format(len(connections)))
        for connection in connections:
            LOGGER.info('{}- {}'.format(SPACE, connection))

        object_sets = set(cmds.ls(connections, type='objectSet'))
        if not object_sets:
            LOGGER.error("Given item belongs to no object_set")
            return []
        LOGGER.info('object_sets {}'.format(len(object_sets)))
        set_connections = []
        for object_set in object_sets:
            LOGGER.info('{}- {}'.format(SPACE, object_set))
            set_connections.extend(pm.listConnections(object_set))

        bs_nodes = []
        bcs_nodes = []
        if set_connections:
            bs_nodes = pm.ls(set_connections, type='blendShape')
            try:
                bcs_nodes = pm.ls(set_connections, type='DPK_bcs')
            except Exception as e:
                print(e)

        if bs_nodes:
            LOGGER.info('Found {} bs_nodes'.format(len(bs_nodes)))
            for bs_node in bs_nodes:
                LOGGER.info('{}- {}'.format(SPACE, bs_node))

        if bcs_nodes:
            LOGGER.info('Found {} bcs_nodes'.format(len(bcs_nodes)))
            for bcs_node in bcs_nodes:
                LOGGER.info('{}- {}'.format(SPACE, bcs_node))
        return bs_nodes + bcs_nodes


@undoable
def create_corrective_blendshape(geometry, driver_attribute):
    """Create Corrective blendshape."""
    LOGGER.debug('geometry: {}'.format(geometry))
    LOGGER.debug('driver_attribute: {}'.format(driver_attribute))

    if not pm.objExists(geometry):
        raise NameError("Given geometry doesn't exist")

    if not pm.objExists(driver_attribute):
        raise NameError("Given driver_attribute doesn't exist")

    # cmds.undoInfo(openChunk=True)

    # Compute new names
    skinned_bs_name = '{}_{}_skin_bs'.format(geometry, driver_attribute)

    corrective_bs_geo_name = (
        '{}_{}_corrective_bs'.format(geometry, driver_attribute))

    tmp_pose_geo_name = '{}_{}_tmp_pose_geo'.format(geometry, driver_attribute)

    # Duplicate geometry
    duplicates = []
    for name in [skinned_bs_name, corrective_bs_geo_name, tmp_pose_geo_name]:
        new_duplicates = cmds.duplicate(geometry, name=name)
        duplicates.append(new_duplicates[0])

    skinned_bs, corrective_bs_geo, tmp_pose_geo = duplicates

    # cmds.undoInfo(closeChunk=True)

    return tmp_pose_geo


def add_corrective_blendshape(geometry, corrective_bs_geo, driver_attribute):
    """Add Corrective blendshape."""
    LOGGER.debug('geometry: {}'.format(geometry))
    LOGGER.debug('driver_attribute: {}'.format(driver_attribute))

    if not cmds.objExists(geometry):
        raise NameError("Given geometry doesn't exist")

    if not cmds.objExists(driver_attribute):
        raise NameError("Given driver_attribute doesn't exist")

    cmds.undoInfo(openChunk=True)

    # Blendshape
    bs_node_name = '{}_bs_node'.format(geometry)

    # Get already existing blendshape node
    bs_node = ''

    if not bs_node:
        # Create blendshape node
        blendshapes = [corrective_bs_geo]
        base_shape = geometry
        bs_node = cmds.blendShape(blendshapes, base_shape, n=bs_node_name)

    if not cmds.objExists(bs_node):
        raise RuntimeError("bs_node doesn't exist")

    # Driven bs_node attribute
    driven_bs_attr = '{}.{}'.format(bs_node, corrective_bs_geo)

    # Create driven key
    default_value = cmds.getAttr(driver_attribute)

    cmds.setDrivenKeyframe(
        bs_node,
        attribute=driven_bs_attr,
        value=0.0,
        driverValue=0.0,
        currentDriver=driver_attribute)

    cmds.setDrivenKeyframe(
        bs_node,
        attribute=driven_bs_attr,
        value=default_value,
        driverValue=1.0,
        currentDriver=driver_attribute)

    cmds.undoInfo(closeChunk=True)

    return geometry, corrective_bs_geo


def get_input_blendshapes_from_node(blendshape_node=''):
    """
    Return a list containing the input targets of a given blendshape node.
    """
    blendshape_node_inputTarget_attribute = '{}.inputTarget'.format(
        blendshape_node)
    input_targets = cmds.listConnections(
        blendshape_node_inputTarget_attribute)
    return input_targets


def add_input_blendshapes(items, frontOfChain=True, prefix='',
                          topologyCheck=False, indent=0):
    """
    Add last selected item as blendshape target of every other selected item.
    """
    ind = Indent(indent)
    if not items:
        message = ('Please provide at least two items (last being the input '
                   'target and others the object to deform)')
        raise RuntimeError(message)

    deform_items = list(items[:-1])
    target_geo = items[-1]

    bs_nodes = []
    for base_geo in deform_items:
        item_short_name = base_geo.split('|')[-1]
        bs_node_name = f'{prefix}{item_short_name}_bsNode'
        LOGGER.debug('bs_node_name: {bs_node_name}')
        if cmds.objExists(bs_node_name):
            message = f'Name {bs_node_name} already exists'
            LOGGER.warning(message)
            bs_node = bs_node_name
            targets = cmds.blendShape(bs_node, q=True, target=True)
            cmds.blendShape(
                bs_node,
                e=True,
                t=(base_geo, 1, target_geo, 1.0))
        else:
            # raise NameError(message)
            cmds.select(clear=True)
            bs_node = cmds.blendShape(
                target_geo, base_geo, frontOfChain=frontOfChain,
                topologyCheck=topologyCheck, name=bs_node_name)[0]
            targets = cmds.blendShape(bs_node, q=True, target=True)
        bs_nodes.append(bs_node)
        for target in targets:
            target = target.split(':')[-1]
            LOGGER.debug(f'{ind.nt(1)}bs_node: {bs_node}')
            LOGGER.debug(f'{ind.nt(1)}target: {target}')
            bs = '.'.join((bs_node, target))
            LOGGER.debug(f'Setting bs {bs} value to 1...')
            cmds.setAttr(bs, 1)
    return bs_nodes


def get_history(item, indent=0):
    history_nodes = cmds.listHistory(item, levels=0, allConnections=True)
    input_connections = cmds.listConnections(
        item, source=True, destination=False)
    input_type_exceptions = ('displayLayer', )
    output_type_exceptions = ('transferAttributes', )
    shapes = cmds.listRelatives(item, shapes=True)
    LOGGER.debug('{}shapes: {}'.format(SPACE * (indent), shapes))
    real_history_nodes = []
    for node in history_nodes:
        LOGGER.debug("{}- {}".format(SPACE * (indent + 1), node))
        if input_connections:
            if node in input_connections:
                if shapes:
                    if node not in shapes:
                        if cmds.objectType(node) not in input_type_exceptions:
                            real_history_nodes.append(node)
    LOGGER.debug("{}item '{}' has {} real_history_nodes".format(
        SPACE * (indent), item, len(real_history_nodes)))
    for node in real_history_nodes:
        LOGGER.debug("{}- {}".format(SPACE * (indent + 1), node))
    return real_history_nodes
