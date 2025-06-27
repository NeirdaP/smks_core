"""References Module."""
import maya.cmds as mc
import pymel.core as pm
from smks_core.src.logging.constants import SPACE
from smks_core.src.logging.singletons import LOGGER
from smks_core.src.maya.references.cmds import (get_ref_nodes, get_references,
                                                get_ref_namespace,
                                                get_ref_file_path, rename_ref_node,
                                                get_reference_edits_of_type)


def get_references_namespace():
    """Get Reference's associated namespace."""
    return get_references(0)


def rename_ref_node_from_namespace(ref_node):
    """Rename Given Reference Node."""
    # Rename Namespace
    LOGGER.info('{}Getting Namespace from Ref Node...'.format(SPACE))
    # current_namespace = mc.referenceQuery(
    #     ref_node, namespace=True).split(':')[-1]
    current_namespace = get_ref_namespace(ref_node)
    LOGGER.info('{}current_namespace: {}'.format(
        SPACE * 2, current_namespace))

    new_name = '{}RN'.format(current_namespace)

    # Rename Ref Node
    new_ref_node = rename_ref_node(ref_node, new_name)
    LOGGER.info('{}new_ref_node: {}'.format(SPACE * 2, new_ref_node))


def rename_reference(ref_node, search, replace):
    """Rename Both Reference Node and associated Namespace."""

    # Rename Namespace
    LOGGER.info('Renaming Namespace...')
    LOGGER.info('ref_node: {}'.format(ref_node))
    LOGGER.info('search: {}'.format(search))
    LOGGER.info('replace: {}'.format(replace))
    LOGGER.info('{}Getting Namespace from Ref Node...'.format(SPACE))
    # current_namespace = mc.referenceQuery(
    #     ref_node, namespace=True).split(':')[-1]
    current_namespace = get_ref_namespace(ref_node)
    LOGGER.info('{}current_namespace: {}'.format(
        SPACE * 2, current_namespace))
    wanted_namespace = current_namespace.replace(search, replace)
    LOGGER.info('{}wanted_namespace: {}'.format(SPACE * 2, wanted_namespace))
    LOGGER.info('{}current_namespace: {}'.format(
        SPACE * 2, current_namespace))

    if mc.namespace(exists=wanted_namespace):
        raise RuntimeError(
            "new wanted namespace '{}' already exists".format(
                wanted_namespace))
    mc.namespace(rename=[current_namespace, wanted_namespace])
    new_namespace = str(wanted_namespace)
    LOGGER.info('{}new_namespace: {}'.format(SPACE * 2, new_namespace))
    if new_namespace != wanted_namespace:
        raise RuntimeError(
            'new_namespace ({}) is different from wanted namespace ({}).'
            .format(new_namespace, wanted_namespace))

    # Rename Reference Node
    new_name = '{}RN'.format(new_namespace)
    new_ref_node = rename_ref_node(ref_node, new_name)
    if new_ref_node != new_name:
        raise RuntimeError(
            'new_ref_node end up with an unexpected name ({})'.format(
                new_ref_node))

    return new_ref_node


def get_reference_targets(reference_node):
    return pm.referenceQuery(reference_node, editNodes=True, failedEdits=True,
                             successfulEdits=False)


def get_missing_targets(reference_node):
    # List all edit targets for the specified reference node
    edit_targets = get_reference_targets(reference_node)

    existing_targets = set()
    missing_targets = set()
    for target in edit_targets:
        try:
            node = pm.PyNode(target)
            existing_targets.add(node)
        except pm.MayaNodeError as e:
            missing_targets.add(target)

    # print('Existing Targets:')
    # for edit_target in existing_targets:
    #    print(edit_target)

    # print(f'Missing Targets ({len(missing_targets)}):')
    missing_nodes = list()
    for edit_target in missing_targets:
        # print(edit_target)
        name_parts = edit_target.split('|')[-1].split(':')
        # print(f'    ns: {ns}')
        # print(f'    node_name: {node_name}')
        missing_nodes.append(name_parts)

    return missing_nodes


