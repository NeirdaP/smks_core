from smks_core.logging import LOGGER, SPACE, Indent
import maya.cmds as mc
import pymel.core as pm
from smks_core.utils.maya.decorators import undoable
from smks_core.utils.maya.exceptions import InvalidBlendshapeNodeError
from smks_core.naming_conventions import DEFAULT_NAMING_CONVENTION
from smks_core import naming_conventions
from smks_core.utils.maya.pymel_tools import get_pm_types

BLENDSHAPE_TYPES = ('blendShape', 'DPK_bcs')
PM_BLENDSHAPE_TYPES = get_pm_types(BLENDSHAPE_TYPES)


def is_valid_bs_node(bs_node):
    LOGGER.info('bs_node: {}'.format(bs_node))
    LOGGER.info('pm.objectType(bs_node): {}'.format(pm.objectType(bs_node)))
    LOGGER.info('type(bs_node): {}'.format(type(bs_node)))

    if type(bs_node) not in PM_BLENDSHAPE_TYPES:
        raise InvalidBlendshapeNodeError(
            "bs_node '{}' is not of a valid type {}".format(
                bs_node, BLENDSHAPE_TYPES))
    return True


def get_scene_bs_nodes(indent=0):
    bs_nodes = []
    for _type in BLENDSHAPE_TYPES:
        try:
            bs_nodes += mc.ls(typ=_type)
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

        object_sets = set(mc.ls(connections, type='objectSet'))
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

    # mc.undoInfo(openChunk=True)

    # Compute new names
    skinned_bs_name = '{}_{}_skin_bs'.format(geometry, driver_attribute)

    corrective_bs_geo_name = (
        '{}_{}_corrective_bs'.format(geometry, driver_attribute))

    tmp_pose_geo_name = '{}_{}_tmp_pose_geo'.format(geometry, driver_attribute)

    # Duplicate geometry
    duplicates = []
    for name in [skinned_bs_name, corrective_bs_geo_name, tmp_pose_geo_name]:
        new_duplicates = mc.duplicate(geometry, name=name)
        duplicates.append(new_duplicates[0])

    skinned_bs, corrective_bs_geo, tmp_pose_geo = duplicates

    # mc.undoInfo(closeChunk=True)

    return tmp_pose_geo


def add_corrective_blendshape(geometry, corrective_bs_geo, driver_attribute):
    """Add Corrective blendshape."""
    LOGGER.debug('geometry: {}'.format(geometry))
    LOGGER.debug('driver_attribute: {}'.format(driver_attribute))

    if not mc.objExists(geometry):
        raise NameError("Given geometry doesn't exist")

    if not mc.objExists(driver_attribute):
        raise NameError("Given driver_attribute doesn't exist")

    mc.undoInfo(openChunk=True)

    # Blendshape
    bs_node_name = '{}_bs_node'.format(geometry)

    # Get already existing blendshape node
    bs_node = ''

    if not bs_node:
        # Create blendshape node
        blendshapes = [corrective_bs_geo]
        base_shape = geometry
        bs_node = mc.blendShape(blendshapes, base_shape, n=bs_node_name)

    if not mc.objExists(bs_node):
        raise RuntimeError("bs_node doesn't exist")

    # Driven bs_node attribute
    driven_bs_attr = '{}.{}'.format(bs_node, corrective_bs_geo)

    # Create driven key
    default_value = mc.getAttr(driver_attribute)

    mc.setDrivenKeyframe(
        bs_node,
        attribute=driven_bs_attr,
        value=0.0,
        driverValue=0.0,
        currentDriver=driver_attribute)

    mc.setDrivenKeyframe(
        bs_node,
        attribute=driven_bs_attr,
        value=default_value,
        driverValue=1.0,
        currentDriver=driver_attribute)

    mc.undoInfo(closeChunk=True)

    return geometry, corrective_bs_geo


def get_input_blendshapes_from_node(blendshape_node=''):
    """
    Return a list containing the input targets of a given blendshape node.
    """
    blendshape_node_inputTarget_attribute = '{}.inputTarget'.format(
        blendshape_node)
    input_targets = mc.listConnections(
        blendshape_node_inputTarget_attribute)
    return input_targets


def add_input_blendshape(
        target_geo, base_geo, frontOfChain=True, prefix='',
        topologyCheck=False, naming_convention=None, indent=0):
    """
    Add last selected item as blendshape target of every other selected item.
    """
    ind = Indent(indent)

    if naming_convention is None:
        naming_convention = DEFAULT_NAMING_CONVENTION
    naming_conventions.check_convention(naming_convention)

    # target_geo = pm.PyNode(target_geo)
    if not pm.objExists(target_geo):
        raise RuntimeError(
            'target_geo {} does not exist'.format(target_geo))

    # base_geo = pm.PyNode(base_geo)
    if not pm.objExists(base_geo):
        raise RuntimeError('base_geo {} does not exist'.format(base_geo))

    if type(target_geo) != type(base_geo):
        raise TypeError(
            'Unable to connect items of different types:\n'
            '{0}target_shape: \'{1}\' ({2})\n'
            '{0}initial_base_shape: \'{3}\' ({4})'.format(
                SPACE, target_geo, target_geo.type(), base_geo,
                base_geo.type()))

    LOGGER.info('prefix: {}'.format(prefix))
    LOGGER.info('base_geo.nodeName: {}'.format(base_geo.nodeName(
        stripNamespace=True)))

    bs_node_name = naming_convention.get_name(
        '{}{}'.format(prefix, base_geo.nodeName(stripNamespace=True)),
        'blendShape')
    LOGGER.debug('bs_node_name: {}'.format(bs_node_name))
    if pm.objExists(bs_node_name):
        LOGGER.warning('Name {} already exists'.format(bs_node_name))
        bs_node = pm.PyNode(bs_node_name)
        bs_node = pm.blendShape(
            bs_node,
            e=True,
            t=(base_geo, 1, target_geo, 1.0))
    else:
        pm.select(clear=True)
        LOGGER.debug('target_geo: {}'.format(target_geo))
        LOGGER.debug('base_geo: {}'.format(base_geo))
        LOGGER.debug(
            'pm.blendShape({}, {}, frontOfChain={}, topologyCheck={}, name={})'
            .format(
                target_geo, base_geo, frontOfChain, topologyCheck,
                bs_node_name))
        bs_node = pm.blendShape(
            target_geo, base_geo, frontOfChain=frontOfChain,
            topologyCheck=topologyCheck, name=bs_node_name)[0]

    # for target in pm.blendShape(bs_node, q=True, target=True):
    for weight in pm.listAttr(bs_node.w, m=True):
        # target = target.split(':')[-1]
        LOGGER.debug('{}bs_node: {}'.format(ind.nt(1), bs_node))
        LOGGER.debug('{}weight: {}'.format(ind.nt(1), weight))
        bs = pm.Attribute('{}.{}'.format(str(bs_node), weight))
        LOGGER.debug('{}Setting weight {} value to 1...'.format(
            ind.nt(2), weight))
        # pm.setAttr(bs, 1)
        bs.set(1)
    return bs_node


def add_input_blendshapes(
        items, frontOfChain=True, prefix='', topologyCheck=False, indent=0):
    """
    Add last selected item as blendshape target of every other selected item.
    """
    ind = Indent(indent)
    if not items:
        message = (
            'Please provide at least two items (last being the input target '
            'and others the object to deform)')
        raise RuntimeError(message)

    deform_items = list(items[:-1])
    target_geo = items[-1]

    bs_nodes = []
    for base_geo in deform_items:
        item_short_name = base_geo.split('|')[-1]
        bs_node_name = '{}{}_bsNode'.format(prefix, item_short_name)
        LOGGER.debug('bs_node_name: {}'.format(bs_node_name))
        if mc.objExists(bs_node_name):
            message = 'Name {} already exists'.format(bs_node_name)
            LOGGER.warning(message)
            bs_node = bs_node_name
            targets = mc.blendShape(bs_node, q=True, target=True)
            mc.blendShape(
                bs_node,
                e=True,
                t=(base_geo, 1, target_geo, 1.0))
        else:
            # raise NameError(message)
            mc.select(clear=True)
            bs_node = mc.blendShape(
                target_geo, base_geo, frontOfChain=frontOfChain,
                topologyCheck=topologyCheck, name=bs_node_name)[0]
            targets = mc.blendShape(bs_node, q=True, target=True)
        bs_nodes.append(bs_node)
        for target in targets:
            target = target.split(':')[-1]
            LOGGER.debug('{}bs_node: {}'.format(ind.nt(1), bs_node))
            LOGGER.debug('{}traget: {}'.format(ind.nt(1), target))
            bs = '.'.join((bs_node, target))
            LOGGER.debug('Setting bs {} value to 1...'.format(bs))
            mc.setAttr(bs, 1)
    return bs_nodes


def get_blendshapes_name_from_node(bs_node):
    try:
        is_valid_bs_node(bs_node)
    except InvalidBlendshapeNodeError:
        raise InvalidBlendshapeNodeError(
            'given bs_node is not of type blendShape ({})'
            .format(mc.objectType(bs_node)))
    return pm.listConnections(bs_node.inputTarget)
    # listAttr is non reliable with blendshapes that have a namespace
    # return mc.listAttr("{}.weight".format(bs_node), m=True)


def get_item_blendshapes(item):
    bs_nodes = get_blendshapes_nodes_from_item(item)
    blendshapes = []
    for bs_node in bs_nodes:
        blendshapes += get_blendshapes_name_from_node(bs_node)
    return blendshapes


def get_history(item, indent=0):
    history_nodes = mc.listHistory(item, levels=0, allConnections=True)
    input_connections = mc.listConnections(
        item, source=True, destination=False)
    input_type_exceptions = ('displayLayer', )
    output_type_exceptions = ('transferAttributes', )
    shapes = mc.listRelatives(item, shapes=True)
    LOGGER.debug('{}shapes: {}'.format(SPACE * (indent), shapes))
    real_history_nodes = []
    for node in history_nodes:
        LOGGER.debug("{}- {}".format(SPACE * (indent + 1), node))
        if input_connections:
            if node in input_connections:
                if shapes:
                    if node not in shapes:
                        if mc.objectType(node) not in input_type_exceptions:
                            real_history_nodes.append(node)
    LOGGER.debug("{}item '{}' has {} real_history_nodes".format(
        SPACE * (indent), item, len(real_history_nodes)))
    for node in real_history_nodes:
        LOGGER.debug("{}- {}".format(SPACE * (indent + 1), node))
    return real_history_nodes


def get_static_blendshapes(bs_node, indent=0):
    is_valid_bs_node(bs_node)
    blendshape_names = get_blendshapes_name_from_node(bs_node)
    amount = 0
    if blendshape_names:
        amount = len(blendshape_names)
    LOGGER.debug("{}bs_node '{}' has {} blendshapes".format(
        SPACE * (indent + 0), bs_node, amount))
    for bs_name in blendshape_names:
        LOGGER.debug('{}- {}'.format(SPACE * (indent + 1), bs_name))

    connections = mc.listConnections(bs_node)
    cn_amount = 0
    if connections:
        cn_amount = len(connections)
    LOGGER.debug("{}bs_node '{}' has {} connections".format(
        SPACE * (indent + 0), bs_node, cn_amount))
    static_blendshapes = []
    for connection in connections:
        for bs_name in blendshape_names:
            if bs_name in connection:
                LOGGER.debug('{}- {}'.format(SPACE * (indent + 1), bs_name))
                history_nodes = get_history(connection, indent=(indent + 1))
                if not history_nodes:
                    LOGGER.debug('{}{} has no history'.format(
                        SPACE * (indent + 2), connection))
                    static_blendshapes.append(connection)
    LOGGER.debug("{}bs_node has {} static_blendshapes".format(
        SPACE * (indent), len(static_blendshapes)))
    for bs in static_blendshapes:
        LOGGER.debug('{}- {}'.format(SPACE * (indent + 1), bs))
    return static_blendshapes


def get_all_static_blendshapes(create_set=True, indent=0):
    bs_nodes = get_scene_bs_nodes(indent=indent)
    static_blendshapes = []
    for bs_node in bs_nodes:
        static_blendshapes += get_static_blendshapes(
            bs_node, indent=(indent + 1))
    for bs in static_blendshapes:
        LOGGER.debug('{}- {}'.format(SPACE * (indent + 1), bs))
    if create_set:
        mc.sets(static_blendshapes, n='static_blendshapes_set')
    return static_blendshapes


def delete_static_blendshapes(bs_node, indent=0):
    is_valid_bs_node(bs_node)
    mc.delete(get_static_blendshapes(bs_node))


def delete_all_static_blendshapes(indent=0):
    bs_nodes = get_scene_bs_nodes(indent=indent)
    for bs_node in bs_nodes:
        delete_static_blendshapes(bs_node, indent=(indent + 1))
