"""BlendShape Tools Module."""
# Maya
from maya import cmds

# Pymel
from pymel import core as pm

# Core - Utils
from smks_core.src.smks_utils.logging import LOGGER, SPACE, Indent

# Core - Maya
from smks_core.src.maya.decorators import undoable

# Core - Maya - Naming
from smks_core.src.maya.naming_conventions.constants import (
    DEFAULT_NAMING_CONVENTION)
from smks_core.src.maya.naming_conventions.utils import check_convention

# Local Relative Imports
from smks_core.src.maya.core.nodes.dg.deformers.get import get_connected_deformers
from smks_core.src.maya.core.nodes.dg.deformers.tools import disable_deformers
from .dg.enums import MayaDgType
from .naming.utils import get_base_name


def get_input_blendshapes_from_item(item=''):
    """Return a list of input blendshapes of a given item."""
    related_blendshape_nodes = get_connected_deformers(
        item=item, deformer_type='blendshape')
    if not related_blendshape_nodes:
        LOGGER.debug(
            "{}Error: item '{}' is not connected to a blendshape node"
            .format(SPACE * 2, item))

    input_targets = []
    for related_blendshape_node in related_blendshape_nodes:
        blendshape_node_inputTarget_attribute = (
            '{}.inputTarget'.format(related_blendshape_node))
        input_targets.extend(pm.listConnections(
            blendshape_node_inputTarget_attribute))

    return input_targets


@undoable
def copy_blendshape_node(blendshape_nodes=(), destination_item=''):
    """
    Copy Blendshape Node.
    Args:
        blendshape_nodes:
        destination_item:

    Returns:

    """

    if not pm.objExists(destination_item):
        raise RuntimeError(
            "Given destination_item '{}' doesn't exist.".format(
                destination_item))

    new_blendshape_nodes = []
    for blendshape_node in blendshape_nodes:
        # get source input blendshapes (check if they are all in the scene)
        input_blendshapes = get_input_blendshapes_from_node(blendshape_node)

        destination_item_short = destination_item.split('|')[-1]
        new_bsNode_name = f'{destination_item_short}_bsNode'
        if pm.objExists(new_bsNode_name):
            LOGGER.debug(f'{SPACE * 3}A blendshape node named '
                         f'"{new_bsNode_name}" already exists in the scene. '
                         f'Renaming it...')
            pm.rename(new_bsNode_name, '_'.join([new_bsNode_name, 'old']))
            if pm.objExists(new_bsNode_name):
                raise RuntimeError(f'A blendshape node named '
                                   f'"{new_bsNode_name}" still exists in the '
                                   f'scene even after renaming it!')

        # create a new blendshape node on destination_item with
        # all the source input blendshapes
        LOGGER.debug(f'Creating a new blendShape node nammed: '
                     f'{new_bsNode_name}...')
        new_blendshape_node = pm.blendShape(input_blendshapes,
                                            destination_item, tc=False,
                                            n=new_bsNode_name)
        new_blendshape_nodes.append(new_blendshape_node)

    return new_blendshape_nodes


def create_correctiv_blendshape(base_geo, skin_geo, result_bs=None, name=''):
    """
    Create correctiv blendshape.

    Return a blendshaped item from a base_geo deformed by two target shapes:
    - a skin_geo that is applyied as an inverse blendshape (-1.0)
    - a result_bs that is applyied as an active blendshape (1.0)
    Note: if no result_bs item has been provided, a duplicate of base_geo item
    will be used as a result_bs to later be modified by user.
    """
    # Disable all deformations before duplicate
    disabled_envelopes = disable_deformers(skin_geo)

    base_name = get_base_name(base_geo)
    if result_bs:
        base_name = get_base_name(result_bs)
    name_parts = [base_name, ]
    if name:
        name_parts.append(name)

    result_name = '_'.join(name_parts + ['bs'])
    corrective_name = '_'.join(name_parts + ['correctiv', 'bs'])
    bs_node_name = '_'.join(name_parts + ['correctiv', 'bsNode'])

    if not result_bs:
        result_bs = pm.duplicate(base_geo, name=result_name)[0]
    base_name = get_base_name(skin_geo)

    # Duplicate skin_geo
    corrective_bs = pm.duplicate(base_geo, name=corrective_name)[0]

    # Re-enable envelopes
    if disabled_envelopes:
        for envelope_attr, value in disabled_envelopes.items():
            LOGGER.info(f"Setting '{envelope_attr}' to value: {value}")
            cmds.setAttr(envelope_attr, value)

    # Create a blendShape that starts with skin_geo as the base, and blends
    # in result_bs and correctiv_bs as targets.
    bs_node = pm.blendShape(skin_geo, result_bs, corrective_bs,
                           name=bs_node_name)[0]

    blendshapes = pm.blendShape(bs_node, q=True, target=True)

    # Set blendshapes Weight to 1.0
    weights = (-1.0, 1.0)
    for i, (bs, weight) in enumerate(zip(blendshapes, weights)):
        pm.blendShape(bs_node, e=True, weight=(i, weight))

    return corrective_bs


def set_blendshape_weight(bs_node, blendshape_weight):
    assert bs_node, (f'Expected a blend shape node, got: {bs_node} of type: '
                     f'{type(bs_node)}.')
    # for target in pm.blendShape(bs_node, q=True, target=True):
    for weight in pm.listAttr(bs_node.w, m=True):
        # target = target.split(':')[-1]
        bs = pm.PyNode(f'{str(bs_node)}.{weight}')
        # pm.setAttr(bs, 1)
        bs.set(blendshape_weight)


def add_input_blendshape(target_geo, base_geo, front_of_chain=True, prefix='',
                         topology_check=False, naming_convention=None,
                         blendshape_weight=1):
    """
    Add last selected item as blendshape target of every other selected item.
    """

    if naming_convention is None:
        naming_convention = DEFAULT_NAMING_CONVENTION
    check_convention(naming_convention)

    # target_geo = pm.PyNode(target_geo)
    if not pm.objExists(target_geo):
        raise RuntimeError(f'Expected a target_geo, got: {target_geo}.')

    # base_geo = pm.PyNode(base_geo)
    if not pm.objExists(base_geo):
        raise RuntimeError(f'Expected a base_geo, got: {base_geo}.')

    if type(target_geo) != type(base_geo):
        raise TypeError(
            f'Unable to connect items of different types:\n'
            f'{SPACE}target_shape: \'{target_geo}\' ({target_geo.type()})\n'
            f'{SPACE}initial_base_shape: \'{base_geo}\' ({base_geo.type()})')

    LOGGER.debug(f'prefix: {prefix}')
    LOGGER.debug(f'base_geo.nodeName: {base_geo.nodeName(stripNamespace=True)}')

    bs_node_name = naming_convention.get_name(
        f'{prefix}{base_geo.nodeName(stripNamespace=True)}',
            MayaDgType.BLENDSHAPE)
    LOGGER.debug(f'bs_node_name: {bs_node_name}')
    if pm.objExists(bs_node_name):
        LOGGER.warning(f'Name {bs_node_name} already exists')
        bs_node = pm.PyNode(bs_node_name)
        pm.blendShape(bs_node, e=True, t=(base_geo, 1, target_geo, 1.0))
        LOGGER.info(f'bs_node: {bs_node}')
    else:
        pm.select(clear=True)
        LOGGER.debug(f'target_geo: {target_geo}')
        LOGGER.debug(f'base_geo: {base_geo}')
        LOGGER.debug(f'pm.blendShape({target_geo}, {base_geo}, '
                     f'frontOfChain={front_of_chain}, '
                     f'topologyCheck={topology_check}, name={bs_node_name})')
        bs_node = pm.blendShape(target_geo, base_geo,
                                frontOfChain=front_of_chain,
                                topologyCheck=topology_check,
                                name=bs_node_name)[0]
        LOGGER.info(f'bs_node: {bs_node}')

    if blendshape_weight:
        set_blendshape_weight(bs_node, blendshape_weight)

    return bs_node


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
