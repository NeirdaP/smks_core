"""References Module."""
import maya.cmds as mc
import pymel.core as pm
from smks_core.logging import LOGGER, SPACE
from smks_core.maya.lib import SHARED_REF_NODE, ROOT_NS


def node_is_referenced(node):
    """
    :return: True is input node is referenced, and False otherwise
    :rtype: bool
    """
    LOGGER.info('Checking if node {} is referenced...'.format(node))
    result = pm.referenceQuery(node, isNodeReferenced=True)
    LOGGER.info('result: {}'.format(result))
    return result


def get_ref_nodes(ignore_shared_ref_node=True, top_only=True, indent=0):
    """Return every ref node from the current scene."""
    ref_nodes = mc.ls(type='reference')
    if ignore_shared_ref_node:
        if SHARED_REF_NODE in ref_nodes:
            ref_nodes.remove(SHARED_REF_NODE)

    if top_only:
        top_ref_nodes = []
        for ref_node in ref_nodes:
            if 'sharedReferenceNode' not in ref_node:
                top_ref = mc.referenceQuery(
                    ref_node, referenceNode=True, topReference=True)
                if ref_node == top_ref:
                    top_ref_nodes.append(ref_node)
        return top_ref_nodes
    else:
        return ref_nodes


def get_refEdits(file_path=''):
    """Return Reference Edits."""
    edit_nodes = mc.referenceQuery(file_path, en=True)
    for edit_node in edit_nodes:
        print(edit_node)

    edit_attrs = mc.referenceQuery(file_path, ea=True)
    print("\nEdit Attrs: %d" % len(edit_attrs))
    for edit_attr in edit_attrs:
        print(edit_attr)

    edit_commands = mc.referenceQuery(
        file_path, ec='disconnectAttr', en=True)
    print("\nEdit Commands: %d" % len(edit_commands))
    for edit_command in edit_commands:
        print(edit_command)

    load_state = mc.referenceQuery(file_path, il=True)
    print("\nLoad State of the Reference: %d" % load_state)

    for edit_command in edit_commands:
        mc.referenceEdit(
            file_path, editCommand='disconnectAttr', removeEdits=True)


def remove_reference_editCommands(file_path='', editCommand=''):
    """Remove Reference Edit."""
    load_state = mc.referenceQuery(file_path, il=True)
    print("\nLoad State of the Reference: %d" % load_state)

    mc.referenceEdit(
        file_path, editCommand=editCommand, removeEdits=True, fld=True,
        scs=True)


def get_references(mode=0):
    """Return every reference nodes from current scene."""
    ref_nodes = get_ref_nodes()

    loaded_ref_nodes = []
    namespaces = []
    for ref_node in ref_nodes:
        if ref_node == SHARED_REF_NODE:
            continue
        if mc.referenceQuery(ref_node, isNodeReferenced=True):
            continue
        if ref_node == '_UNKNOWN_REF_NODE_':
            continue

        load_state = False
        try:
            load_state = mc.referenceQuery(ref_node, isLoaded=True)
        except Exception:
            continue

        if not load_state:
            continue
        namespace = mc.referenceQuery(ref_node, namespace=True)
        loaded_ref_nodes.append(ref_node)
        namespaces.append(namespace)

    if mode == 0:
        return namespaces
    elif mode == 1:
        return loaded_ref_nodes
    elif mode == 2:
        return ref_nodes


def get_ref_namespace(ref_node, short_name=True):
    """Return the namespace for any given reference Node."""
    if not ref_node:
        raise RuntimeError(
            "Given ref_node '{}' does not exist.".format(ref_node))
    item_type = mc.objectType(ref_node)
    if item_type != 'reference':
        raise RuntimeError(
            "Given item '{}' ({}) is not of type 'reference'.".format(
                ref_node, item_type))
    ref_ns = mc.referenceQuery(
        ref_node, namespace=True, shortName=short_name)
    return ref_ns


def get_ref_file_path(ref_node):
    """Return the file_path for any given reference Node."""
    file_path = mc.referenceQuery(ref_node, filename=True)
    return file_path


def remove_reference(ref_node):
    mc.file(get_ref_file_path(ref_node), removeReference=True)


def get_references_namespace():
    """Get Reference's associated namespace."""
    return get_references(0)


def import_reference(ref_node, indent=0):
    """
    Import given reference node's content into scene
    """
    filename = mc.referenceQuery(ref_node, filename=True)

    reference_namespace = mc.referenceQuery(ref_node, namespace=True)

    # import reference filename
    mc.file(filename, importReference=True)

    current_namespace = mc.namespaceInfo(currentNamespace=True)

    if current_namespace == reference_namespace:
        mc.namespace(setNamespace=ROOT_NS)

    # LOGGER.debug(
    #     "{}Moving reference_namespace ({})'s content to "
    #     "lib.ROOT_NS...".format(SPACE * (indent + 3), reference_namespace))
    # mc.namespace(
    #     moveNamespace=[reference_namespace, lib.ROOT_NS],
    #     force=True)

    # LOGGER.debug(
    #     "{}Deleting (now empty) reference_namespace '{}' with all"
    #     " of its content...".format(SPACE * (indent + 3), reference_namespace))
    # mc.namespace(
    #     deleteNamespaceContent=True, removeNamespace=reference_namespace)


def import_references(delete_namespace=True, max_imbrication_degree=8):
    """Import every file from reference in the scene."""
    # List all references
    i = 0
    imported_nodes = []
    while i < max_imbrication_degree:
        ref_nodes = get_ref_nodes()
        if not ref_nodes:
            break
        if ref_nodes:
            for ref_node in ref_nodes:
                # Get file name for each reference
                LOGGER.info("{}- {}...".format(SPACE, ref_node))
                if ref_node != 'sharedReferenceNode':
                    top_ref = mc.referenceQuery(
                        ref_node, referenceNode=True, topReference=True)
                    if ref_node == top_ref:
                        import_reference(ref_node, indent=i)
                        imported_nodes = ref_node
        i += 1
    else:
        raise RuntimeError(
            'Maximum References Imbrication Degree ({}) exceeded!'.format(
                max_imbrication_degree))

    LOGGER.info('Successfully imported {} reference nodes'.format(
        len(imported_nodes)))
    return imported_nodes


def get_ref_root_nodes(ref_node):
    """Return transform type root nodes of a given reference."""
    content_nodes = mc.referenceQuery(ref_node, nodes=True)
    return mc.ls(content_nodes[0], l=True, type='transform')


def delete_ref_nodes():
    """Delete scene's reference nodes."""
    ref_nodes = get_ref_nodes()
    amount = 0
    if ref_nodes:
        amount = len(ref_nodes)
        LOGGER.info('Deleting {} reference nodes...'.format(amount))
        for ref_node in ref_nodes:
            LOGGER.info('{}- {}'.format(SPACE, ref_node))
            mc.lockNode(ref_node, lock=False)
            mc.delete(ref_node)
        LOGGER.info(
            'Deleted {} reference node{} (see script editor for more details).'
            .format(amount, 's' * (amount > 1)))
    else:
        LOGGER.info('No reference node in the current scene.')
    return amount


def edit_ref(ref_node, file_path='', namespace='', node_name=''):
    """Edit any given refenrece's properties."""
    if not mc.objExists(ref_node):
        raise RuntimeError("ref_node '{}' does not exist".format(ref_node))

    if file_path:
        LOGGER.info('Changing ref file_path for: {}'.format(file_path))
        LOGGER.info('{}Reloading reference...'.format(SPACE))
        mc.file(file_path, loadReference=ref_node)

    if namespace:
        current_namespace = get_ref_namespace(ref_node)
        LOGGER.info(
            "Changing ref namespace ('{}') for: {}".format(
                current_namespace, namespace))
        mc.namespace(rename=[current_namespace, namespace])

    if node_name:
        LOGGER.info('Changing ref node_name for: {}'.format(node_name))
        # Unlocking Ref Node
        LOGGER.info('{}Unlocking Ref Node...'.format(SPACE))
        mc.lockNode(ref_node, lock=False)

        # Rename Ref Node
        LOGGER.info('Renaming Ref Node {} into {}...'.format(
            SPACE, ref_node, node_name))
        new_ref_node = mc.rename(ref_node, node_name)
        LOGGER.info(
            '{}new_ref_node: {}'.format(SPACE * 2, new_ref_node))

        # Relocking Ref Node
        mc.lockNode(new_ref_node, lock=True)
        return new_ref_node
    return ref_node


def rename_ref_node(ref_node, name):
    """ Rename given ref_node with specified name."""

    if mc.objExists(name):
        raise RuntimeError("An item named '{}' already exists.".format(name))

    #   Unlocking Ref Node
    LOGGER.info('{}Unlocking Ref Node...'.format(SPACE))
    mc.lockNode(ref_node, lock=False)

    #   Rename Ref Node
    LOGGER.info('Renaming Ref Node {} into {}...'.format(
        SPACE, ref_node, name))
    new_ref_node = mc.rename(ref_node, name)
    LOGGER.info('{}new_ref_node: {}'.format(SPACE * 2, new_ref_node))

    #   Relocking Ref Node
    mc.lockNode(new_ref_node, lock=True)

    return new_ref_node


def replace_reference(search, replace):
    """Replace a reference by another existing reference."""
    LOGGER.info('Getting reference nodes...')
    ref_nodes = get_ref_nodes()

    for ref_node in ref_nodes:
        LOGGER.info('{}- {}'.format(SPACE, ref_node))
        if search in ref_node:
            new_name = ref_node.replace(search, replace)
            LOGGER.info('{}'.format(new_name))

            # Change ForAnim Path
            LOGGER.info('{}Changing ForAnim Path...'.format(SPACE))
            current_path = get_ref_file_path(ref_node)
            LOGGER.info(
                '{}current_path: {}'.format(SPACE * 2, current_path))
            new_path = current_path.replace(search, replace)
            LOGGER.info('{}new_path: {}'.format(SPACE * 2, new_path))
            LOGGER.info('{}Reloading reference from new_path...'.format(
                SPACE))
            mc.file(new_path, loadReference=ref_node)

            # Rename Namespace
            LOGGER.info('{}Renaming Namespace...'.format(SPACE))
            current_namespace = get_ref_namespace(ref_node)
            LOGGER.info('{}current_namespace: {}'.format(
                SPACE * 2, current_namespace))
            new_namespace = current_namespace.replace(search, replace)
            LOGGER.info(
                '{}new_namespace: {}'.format(SPACE * 2, new_namespace))
            mc.namespace(rename=[current_namespace, new_namespace])

            new_ref_node = rename_ref_node(ref_node, new_name)
            LOGGER.info('{}new_ref_node: {}'.format(SPACE * 2, new_ref_node))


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


def unload_reference(ref_node):
    mc.file(unloadReference=ref_node)


def get_reference_edits_of_type(item, attribute, edit_type='connectAttr'):
    """
    Return a list of reference edits of specific edit_type that affect given
    item.attribute
    """
    LOGGER.info('listing referenceEdits...')
    full_name_attribute = '{}.{}'.format(str(item.longName()), str(attribute))
    LOGGER.info('full_name_attribute: {}'.format(full_name_attribute))
    if not mc.objExists(full_name_attribute):
        raise AttributeError(
            'Specified attribute "{}"" does not exist.'.format(
                full_name_attribute))
    edits = mc.referenceQuery(
        full_name_attribute,
        editCommand=edit_type,
        failedEdits=True,
        successfulEdits=False,
        editStrings=True,
    )
    for edit in edits:
        LOGGER.info('{}- {}'.format(SPACE, edit))
    return edits


def remove_reference_edits_of_type(
        ref_node, item, attribute, edit_type='connectAttr'):
    """
    Removeany reference edit of specific edit_type that affects given
    item.attribute
    """
    LOGGER.info('ref_node: {}'.format(ref_node))
    LOGGER.info('item: {}'.format(item))
    LOGGER.info('attribute: {}'.format(attribute))

    edits = get_reference_edits_of_type(item, attribute, edit_type=edit_type)
    for edit in edits:
        LOGGER.info('{}- {}'.format(SPACE, edit))
    LOGGER.info('Removing {} reference edits...'.format(len(edits)))

    mc.file(unloadReference=str(ref_node))
    try:
        LOGGER.info('{}Removing referenceEdits {}...'.format(SPACE, edit))
        mc.referenceEdit(
            '{}.{}'.format(str(item), str(attribute)),
            editCommand=edit_type, removeEdits=True)

        remaining_edits = get_reference_edits_of_type(
            item, attribute, edit_type=edit_type)
        if remaining_edits:
            LOGGER.warning('{}/{} edits remain after removing them.'.format(
                len(edits), len(remaining_edits)))
        for edit in remaining_edits:
            LOGGER.info('{}- {}'.format(SPACE, edit))

    except Exception:
        raise
    finally:
        mc.file(loadReference=str(ref_node))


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


def change_missing_targets(reference_node, old_namespace, new_namespace, check_target=False):
    """
    Example:
    from smks_core.utils.maya.references import get_missing_targets, change_missing_targets
    ref_node = 'quickosQ102Naruto_id1RN'
    #print(get_missing_targets(ref_node))
    change_missing_targets(ref_node, 'quickosQ102Naruto_id1:Quickos_id1:', 'quickosQ102Naruto_id1:quickos_id1:', check_target=True)

    Args:
        reference_node:
        old_namespace:
        new_namespace:
        check_target:

    Returns:

    """
    missing_targets = get_missing_targets(reference_node)
    failed = set()
    for target_name_parts in missing_targets:
        target = target_name_parts[-1]
        old_target = f'{old_namespace}{target}'
        new_target = f'{new_namespace}{target}'
        if check_target:
            try:
                pm.PyNode(new_target)
                failed.add(new_target)
            except Exception as e:
                LOGGER.warning(str(e))
        pm.referenceEdit(reference_node, changeEditTarget=(old_target, new_target))
    pm.referenceEdit(reference_node, applyFailedEdits=True)

    LOGGER.info(f'{len(failed)} failed during change.')
    for fail in failed:
        LOGGER.info(f'    - {fail}')
