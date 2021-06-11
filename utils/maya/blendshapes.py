import logging
import maya.cmds as mc
import pymel.core as pm
from . import lib
from . import decorators
from smks_core.rigging import naming

SPACE = ' ' * 4


def is_valid_bs_node(bs_node):
    if mc.objectType(bs_node) not in lib.BLENDSHAPE_TYPES:
        raise RuntimeError("bs_node '{}' is not of a valid type {}".format(
            bs_node, lib.BLENDSHAPE_TYPES))
    return True


def get_scene_bs_nodes(indent=0):
    bs_nodes = []
    for _type in lib.BLENDSHAPE_TYPES:
        try:
            bs_nodes += mc.ls(typ=_type)
        except Exception as e:
            logging.debug(e)
    logging.debug('{}{} bs_nodes were found in the scene.'.format(
        SPACE * (indent), len(bs_nodes)))
    return bs_nodes


def get_blendshapes_nodes_from_item(item):
    """Return a list of blendshape nodes affecting given item."""
    logging.debug("Getting blendshape nodes from item '{}'...".format(item))

    # Get Shapes
    shapes = pm.listRelatives(item, shapes=True, fullPath=True)
    if not shapes:
        logging.error("Given item has no shape")
        return []
    logging.debug('shapes {}'.format(len(shapes)))

    # Get Connections
    connections = []
    for shape in shapes:
        shape_connections = pm.listConnections(shape)
        if shape_connections:
            connections.extend(shape_connections)

    if not connections:
        logging.error("Given item has no connections")
        return []
    else:
        logging.debug('connections {}'.format(len(connections)))
        for connection in connections:
            logging.debug('{}- {}'.format(SPACE, connection))

        object_sets = set(mc.ls(connections, type='objectSet'))
        if not object_sets:
            logging.error("Given item belongs to no object_set")
            return []
        logging.debug('object_sets {}'.format(len(object_sets)))
        set_connections = []
        for object_set in object_sets:
            logging.debug('{}- {}'.format(SPACE, object_set))
            set_connections.extend(pm.listConnections(object_set))

        bs_nodes = []
        bcs_nodes = []
        if set_connections:
            bs_nodes = pm.ls(set_connections, type='blendShape')
            try:
                bcs_nodes = pm.ls(set_connections, type='DPK_bcs')
            except Exception as e:
                print e

        if bs_nodes:
            logging.debug('Found {} bs_nodes'.format(len(bs_nodes)))
            for bs_node in bs_nodes:
                logging.debug('{}- {}'.format(SPACE, bs_node))

        if bcs_nodes:
            logging.debug('Found {} bcs_nodes'.format(len(bcs_nodes)))
            for bcs_node in bcs_nodes:
                logging.debug('{}- {}'.format(SPACE, bcs_node))
        return bs_nodes + bcs_nodes


@decorators.undoable
def create_corrective_blendshape(geometry, driver_attribute):
    """Create Corrective blendshape."""
    logging.debug('geometry: {}'.format(geometry))
    logging.debug('driver_attribute: {}'.format(driver_attribute))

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
    logging.debug('geometry: {}'.format(geometry))
    logging.debug('driver_attribute: {}'.format(driver_attribute))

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
        input_target, main_item, frontOfChain=True, prefix='',
        topologyCheck=False, naming_convention=None):
    """
    Add last selected item as blendshape target of every other selected item.
    """

    if naming_convention is None:
        naming_convention = naming.DEFAULT_NAMING_CONVENTION
    naming.check_convention(naming_convention)

    # input_target = pm.PyNode(input_target)
    if not pm.objExists(input_target):
        raise RuntimeError(
            'input_target {} does not exist'.format(input_target))

    # main_item = pm.PyNode(main_item)
    if not pm.objExists(main_item):
        raise RuntimeError('main_item {} does not exist'.format(main_item))

    bs_node_name = naming_convention.get_name(
        '{}{}'.format(prefix, main_item.nodeName()), 'blendShape')
    logging.debug('bs_node_name: {}'.format(bs_node_name))
    if pm.objExists(bs_node_name):
        logging.warning('Name {} already exists'.format(bs_node_name))
        bs_node = pm.PyNode(bs_node_name)
        bs_node = pm.blendShape(
            bs_node,
            e=True,
            t=(main_item, 1, input_target, 1.0))
    else:
        pm.select(clear=True)
        bs_node = pm.blendShape(
            input_target, main_item, frontOfChain=frontOfChain,
            topologyCheck=topologyCheck, name=bs_node_name)[0]

    # for target in pm.blendShape(bs_node, q=True, target=True):
    for weight in pm.listAttr(bs_node.w, m=True):
        # target = target.split(':')[-1]
        logging.debug('{}bs_node: {}'.format(SPACE, bs_node))
        logging.debug('{}weight: {}'.format(SPACE, weight))
        bs = pm.Attribute('{}.{}'.format(str(bs_node), weight))
        logging.debug('{}Setting weight {} value to 1...'.format(
            SPACE * 2, weight))
        # pm.setAttr(bs, 1)
        bs.set(1)
    return bs_node


def add_input_blendshapes(
        items, frontOfChain=True, prefix='', topologyCheck=False):
    """
    Add last selected item as blendshape target of every other selected item.
    """

    if not items:
        message = (
            'Please provide at least two items (last being the input target '
            'and others the object to deform)')
        raise RuntimeError(message)

    deform_items = list(items[:-1])
    input_target = items[-1]

    bs_nodes = []
    for item in deform_items:
        item_short_name = item.split('|')[-1]
        bs_node_name = '{}{}_bsNode'.format(prefix, item_short_name)
        logging.debug('bs_node_name: {}'.format(bs_node_name))
        if mc.objExists(bs_node_name):
            message = 'Name {} already exists'.format(bs_node_name)
            logging.warning(message)
            bs_node = bs_node_name
            targets = mc.blendShape(bs_node, q=True, target=True)
            mc.blendShape(
                bs_node,
                e=True,
                t=(item, 1, input_target, 1.0))
        else:
            # raise NameError(message)
            mc.select(clear=True)
            bs_node = mc.blendShape(
                input_target, item, frontOfChain=frontOfChain,
                topologyCheck=topologyCheck, name=bs_node_name)[0]
            targets = mc.blendShape(bs_node, q=True, target=True)
        bs_nodes.append(bs_node)
        for target in targets:
            target = target.split(':')[-1]
            logging.debug('{}bs_node: {}'.format(SPACE, bs_node))
            logging.debug('{}traget: {}'.format(SPACE, target))
            bs = '.'.join((bs_node, target))
            logging.debug('Setting bs {} value to 1...'.format(bs))
            mc.setAttr(bs, 1)
    return bs_nodes


def get_blendshapes_name_from_node(bs_node):
    is_valid_bs_node(bs_node)
    if not mc.objectType(bs_node) in ('blendShape', 'DPK_bcs'):
        logging.error(
            'given bs_node is not of type blendShape ({})'
            .format(mc.objectType(bs_node)))
        return []
    return mc.listAttr("{}.weight".format(bs_node), m=True)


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
    logging.debug('{}shapes: {}'.format(SPACE * (indent), shapes))
    real_history_nodes = []
    for node in history_nodes:
        logging.debug("{}- {}".format(SPACE * (indent + 1), node))
        if input_connections:
            if node in input_connections:
                if shapes:
                    if node not in shapes:
                        if mc.objectType(node) not in input_type_exceptions:
                            real_history_nodes.append(node)
    logging.debug("{}item '{}' has {} real_history_nodes".format(
        SPACE * (indent), item, len(real_history_nodes)))
    for node in real_history_nodes:
        logging.debug("{}- {}".format(SPACE * (indent + 1), node))
    return real_history_nodes


def get_deform_history(item, indent=0):
    history_nodes = mc.listHistory(item, levels=0, allConnections=True)
    future_history_nodes = mc.listHistory(
        item, levels=0, future=True, allConnections=True)
    # input_connections = mc.listConnections(
    #     item, source=True, destination=False)
    # input_type_exceptions = ('displayLayer', )
    # output_type_exceptions = ('transferAttributes', )
    # shapes = mc.listRelatives(item, shapes=True)
    # logging.debug('{}shapes: {}'.format(SPACE * (indent), shapes))
    real_history_nodes = []
    for node in history_nodes:
        # logging.debug("{}- {}".format(SPACE * (indent + 1), node))
        # if input_connections:
        #     if node in input_connections:
        #         if shapes:
        #             if node not in shapes:
        #                 if mc.objectType(node) not in input_type_exceptions:
        #                     real_history_nodes.append(node)
        real_history_nodes.append(node)
    for node in future_history_nodes:
        real_history_nodes.append(node)
    logging.debug("{}item '{}' has {} real_history_nodes".format(
        SPACE * (indent), item, len(real_history_nodes)))
    for node in real_history_nodes:
        logging.debug("{}- {}".format(SPACE * (indent + 1), node))
    return real_history_nodes


def get_static_blendshapes(bs_node, indent=0):
    is_valid_bs_node(bs_node)
    blendshape_names = get_blendshapes_name_from_node(bs_node)
    amount = 0
    if blendshape_names:
        amount = len(blendshape_names)
    logging.debug("{}bs_node '{}' has {} blendshapes".format(
        SPACE * (indent + 0), bs_node, amount))
    for bs_name in blendshape_names:
        logging.debug('{}- {}'.format(SPACE * (indent + 1), bs_name))

    connections = mc.listConnections(bs_node)
    cn_amount = 0
    if connections:
        cn_amount = len(connections)
    logging.debug("{}bs_node '{}' has {} connections".format(
        SPACE * (indent + 0), bs_node, cn_amount))
    static_blendshapes = []
    for connection in connections:
        for bs_name in blendshape_names:
            if bs_name in connection:
                logging.debug('{}- {}'.format(SPACE * (indent + 1), bs_name))
                history_nodes = get_history(connection, indent=(indent + 1))
                if not history_nodes:
                    logging.debug('{}{} has no history'.format(
                        SPACE * (indent + 2), connection))
                    static_blendshapes.append(connection)
    logging.debug("{}bs_node has {} static_blendshapes".format(
        SPACE * (indent), len(static_blendshapes)))
    for bs in static_blendshapes:
        logging.debug('{}- {}'.format(SPACE * (indent + 1), bs))
    return static_blendshapes


def get_all_static_blendshapes(create_set=True, indent=0):
    bs_nodes = get_scene_bs_nodes(indent=indent)
    static_blendshapes = []
    for bs_node in bs_nodes:
        static_blendshapes += get_static_blendshapes(
            bs_node, indent=(indent + 1))
    for bs in static_blendshapes:
        logging.debug('{}- {}'.format(SPACE * (indent + 1), bs))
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
