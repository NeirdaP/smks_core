"""BlendShape Tools Module."""
import pymel.core as pm
import smks_core.utils.maya.attributes.add

from smks_core.maya import naming_conventions
from smks_core.logging import LOGGER, SPACE, Indent
from smks_core.maya.naming_conventions import DEFAULT_NAMING_CONVENTION
from smks_core.utils.maya import blendshapes, decorators, deformers
from smks_core.utils.maya import naming as maya_name
from smks_core.maya.rigging import add_grouped_blendshapes, naming
from smks_core.maya.rigging import deformers as rig_deformers, safe_duplicate


def get_input_blendshapes_from_item(item=''):
    """Return a list of input blendshapes of a given item."""
    related_blendshape_nodes = deformers.get_connected_deformers(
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


@decorators.undoable
def copy_blendshape_node(blendshape_nodes=[], destination_item=''):
    """Copy Blendshape Node."""
    # if not pm.objExists(source_item):
    #     raise RuntimeError(
    #         "Given source_item '{}' doesn't exist.".format(source_item))

    if not pm.objExists(destination_item):
        raise RuntimeError(
            "Given destination_item '{}' doesn't exist.".format(
                destination_item))

    # get source blendshape node (rename it if necessary)
    # blendshape_nodes = deformers.get_related_deformer(
    #     item=source_item, deformer_type='blendshape')

    new_blendshape_nodes = []
    for blendshape_node in blendshape_nodes:
        # get source input blendshapes (check if they are all in the scene)
        input_blendshapes = blendshapes.get_input_blendshapes_from_node(
            blendshape_node=blendshape_node)

        destination_item_short = destination_item.split('|')[-1]
        new_bsNode_name = '{}_bsNode'.format(destination_item_short)
        if pm.objExists(new_bsNode_name):
            LOGGER.debug(
                '{}A blendshape node named "{}" already exists in the scene. '
                'Renaming it...'.format(SPACE * 3, new_bsNode_name))
            pm.rename(new_bsNode_name, '_'.join([new_bsNode_name, 'old']))
            if pm.objExists(new_bsNode_name):
                raise RuntimeError(
                    'A blendshape node named "{}" still exists in the scene '
                    'even after renaming it!'.format(new_bsNode_name))

        # create a new blendshape node on destination_item with
        # all the source input blendshapes
        LOGGER.debug('Creating a new blendShape node nammed: {}...'.format(
            new_bsNode_name))
        new_blendshape_node = pm.blendShape(
            input_blendshapes, destination_item, tc=False, n=new_bsNode_name)
        new_blendshape_nodes.append(new_blendshape_node)

    return new_blendshape_nodes


def add_grouped_attrs(base_item, attrs_hierarchy_dict, search_replace={}):
    """Add Grouped Attrs."""
    attrs = []
    separators = []
    for attr_name, children_dict in attrs_hierarchy_dict.items():
        if children_dict:
            nice_name = str(attr_name)
            for search, replace in search_replace.items():
                nice_name = attr_name.replace(search, replace)
            separators.append(
                smks_core.utils.maya.attributes.add.add_attr(
                    base_item, 'separator', attr_name, nn=nice_name))
            add_grouped_attrs(
                base_item, children_dict, search_replace=search_replace)
        else:
            attrs.append(
                smks_core.utils.maya.attributes.add.add_attr(
                    base_item, 'double', attr_name,
                    min_value=0, max_value=10))
    return attrs


def remote_blendshapes(
        bs_node='', bs_grp='', base_item='', remote_item=None,
        remote_factor=1.0):
    """Remote blendShapes."""
    if (not bs_node and not bs_grp) or (bs_node and bs_grp):
        LOGGER.error('Please provide either a blendShape node or a bs group')
        return False
    elif bs_grp and not bs_node:
        bs = add_grouped_blendshapes.get_shaped_children(bs_grp)
        hierarchy_dict = add_grouped_blendshapes.get_hierarchy_dict(bs_grp)
        bs_node = pm.blendShape(
            bs, base_item, name='{}_bs_node'.format(base_item))[0]
    elif bs_node and not bs_grp:
        bs_node_exists = pm.objExists(bs_node)
        bs_node_type = pm.objectType(bs_node)
        if not bs_node_exists or bs_node_type != 'blendShape':
            LOGGER.error('Please provide a blendShape node')
            return False
    else:
        LOGGER.error('Unexpected event.')
        return False

    LOGGER.debug('bs_node {}...'.format(bs_node))

    if not remote_item:
        remote_item = pm.createNode('transform', name='{}_remote_null')

    # Get bs_names --------------------------------------------------------
    LOGGER.debug('Getting bs_names from bs_node {}...'.format(bs_node))
    bs_names = blendshapes.get_blendshapes_name_from_node(bs_node)
    if not bs_names:
        LOGGER.error('No blendShapes could be found from given node.')
        return False

    add_grouped_attrs(
        remote_item, hierarchy_dict, search_replace={'_bs_grp': ''})

    for bs_name in bs_names:
        # Add attr to remotely control the blendshape
        remote_attr = '{}.{}'.format(remote_item, bs_name)
        bs_attr = '{}.{}'.format(bs_node, bs_name)
        LOGGER.debug('bs_attr: {}'.format(bs_attr))

        if remote_factor != 1.0:
            # Create mult double linear
            mult = pm.createNode(
                'multDoubleLinear', name='{}_mult'.format(bs_name))
            pm.connectAttr(remote_attr, '{}.input1'.format(mult))
            pm.setAttr('{}.input2'.format(mult), remote_factor)
            pm.connectAttr('{}.output'.format(mult), bs_attr)
        else:
            pm.connectAttr(remote_attr, bs_attr)

    pm.select(remote_item, replace=True)


@decorators.undoable
def add_smart_input_blendshape(item):
    """
    Create a new safe duplicate (after temporarily disabling all deformers)
    and connect it as an blendshape of given item.
    """

    """Add Smart Input blendshapes."""
    # LOGGER.debug('Disabling every deforming input node first...')
    # # get inputs
    # LOGGER.debug('{}listing item {} history...'.format(SPACE, item))
    # input_nodes = pm.listHistory(item)
    # envelope_attrs = []
    # for input_node in input_nodes:
    #     node_type = pm.objectType(input_node)
    #     LOGGER.debug('{}- {} (type: {})'.format(
    #         SPACE * 2, input_node, node_type))
    #     envelope_attr = '.'.join([input_node, 'envelope'])
    #     LOGGER.debug('{}Looking for envelope_attr {}'.format(
    #         SPACE * 3, envelope_attr))
    #     if pm.objExists(envelope_attr):
    #         envelope_attrs.append(envelope_attr)
    #         LOGGER.debug('{}Setting enveloppe attr {} to 0...'.format(
    #             SPACE * 4, envelope_attr))
    #         pm.setAttr(envelope_attr, 0)
    #     else:
    #         LOGGER.debug('{}No such attribute.'.format(SPACE * 4))

    # LOGGER.debug('Duplicating item to create input_bs...')
    # short_name = item.split('|')[-1]
    # input_bs = pm.duplicate(
    #     item, rr=True, n='{}_input_bs'.format(short_name))[0]
    # LOGGER.debug('{}input_bs: {}'.format(SPACE, input_bs))
    pm.select(clear=True)
    input_bs = safe_duplicate.safe_duplicate(item, 'input_bs')
    bs_node = add_input_blendshape(input_bs, item)
    # for attr in envelope_attrs:
    #     pm.setAttr(attr, 1)
    return input_bs, bs_node


@decorators.undoable
def add_output_blendshape(item, naming_convention=None):
    """
    Create a new safe duplicate (after temporarily disabling all deformers)
    and connect given item as an active blendshape of this new duplicate.
    """
    if naming_convention is None:
        naming_convention = naming.DEFAULT_NAMING_CONVENTION
    pm.select(clear=True)
    output_bs = safe_duplicate.safe_duplicate(item)
    pm.rename(output_bs, naming_convention.get_name(item, 'output_bs'))
    LOGGER.debug('output_bs: {}'.format(output_bs))
    LOGGER.debug('item: {}'.format(item))
    bs_node = add_input_blendshape(item, output_bs)
    LOGGER.debug('bs_node: {}'.format(bs_node))
    return output_bs, bs_node


@decorators.undoable
def add_smart_input_blendshapes(items):
    """Add smart Input Blendshapes."""
    selection = pm.ls(sl=True)
    pm.select(clear=True)
    bs_nodes = []
    input_bses = []
    for item in items:
        input_bs, bs_node = add_smart_input_blendshape(item)
        input_bses.append(input_bs)
        bs_nodes.append(bs_node)

    pm.select(selection, replace=True)
    return input_bses, list(set(bs_nodes))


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
    disabled_envelopes = rig_deformers.disable_deformers(skin_geo)

    base_name = maya_name.get_base_name(base_geo)
    if result_bs:
        base_name = maya_name.get_base_name(result_bs)
    name_parts = [base_name, ]
    if name:
        name_parts.append(name)

    result_name = '_'.join(name_parts + ['bs'])
    correctiv_name = '_'.join(name_parts + ['correctiv', 'bs'])
    bs_node_name = '_'.join(name_parts + ['correctiv', 'bsNode'])

    if not result_bs:
        result_bs = pm.duplicate(base_geo, name=result_name)[0]
    base_name = maya_name.get_base_name(skin_geo)

    # Duplicate skin_geo
    correctiv_bs = pm.duplicate(base_geo, name=correctiv_name)[0]

    # Re-enable enveloppes
    if disabled_envelopes:
        for envelope_attr in disabled_envelopes:
            LOGGER.debug("Setting '{}' to 1.0".format(envelope_attr))
            pm.setAttr(envelope_attr, 1)

    # Create a blendShape that starts with skin_geo as the base, and blends
    # in result_bs and correctiv_bs as targets.
    bsNode = pm.blendShape(
        skin_geo, result_bs, correctiv_bs, name=bs_node_name)[0]

    blendshapes = pm.blendShape(bsNode, q=True, target=True)

    # Set blendshapes Weight to 1.0
    weights = (-1.0, 1.0)
    for i, (bs, weight) in enumerate(zip(blendshapes, weights)):
        pm.blendShape(bsNode, e=True, weight=(i, weight))

    return correctiv_bs


def set_blendshape_weight(bs_node, blendshape_weight):
    assert bs_node, (f'Expected a blend shape node, got: {bs_node} of type: '
                     f'{type(bs_node)}.')
    # for target in pm.blendShape(bs_node, q=True, target=True):
    for weight in pm.listAttr(bs_node.w, m=True):
        # target = target.split(':')[-1]
        bs = pm.Attribute(f'{str(bs_node)}.{weight}')
        # pm.setAttr(bs, 1)
        bs.set(blendshape_weight)


def add_input_blendshape(
        target_geo, base_geo, front_of_chain=True, prefix='',
        topology_check=False, naming_convention=None,
        blendshape_weight=1, indent=0):
    """
    Add last selected item as blendshape target of every other selected item.
    """
    ind = Indent(indent)

    if naming_convention is None:
        naming_convention = DEFAULT_NAMING_CONVENTION
    naming_conventions.check_convention(naming_convention)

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
        f'{prefix}{base_geo.nodeName(stripNamespace=True)}', 'blendShape')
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
        bs_node = pm.blendShape(target_geo, base_geo, frontOfChain=front_of_chain,
                                topologyCheck=topology_check,
                                name=bs_node_name)[0]
        LOGGER.info(f'bs_node: {bs_node}')

    if blendshape_weight:
        set_blendshape_weight(bs_node, blendshape_weight)

    return bs_node
