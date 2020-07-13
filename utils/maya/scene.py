"""Scene Module."""
import sys
import traceback
import maya.cmds as mc
import maya.mel
import logging


SPACE = ' ' * 4


# Display ---------------------------------------------------------------------
def mPrint(message):
    sys.stdout.write(message + '\n')


# Scene name / path -----------------------------------------------------------
def get_scene_full_path():
    return mc.file(q=True, sn=True)


def delete_unused_nodes():
    logging.debug('Looking for unused nodes in the scene...')
    maya.mel.eval('MLdeleteUnused;')
    return 0


# Plug-ins --------------------------------------------------------------------
def wipe_plugins():
    logging.debug('Looking for unknown plugins in the scene...')
    unknownPlugins = mc.unknownPlugin(q=True, list=True)
    if unknownPlugins:
        logging.debug(
            '{}Found {} unknown plugins:'.format(SPACE, len(unknownPlugins)))
        for plugin in unknownPlugins:
            logging.debug('{}- {}'.format(SPACE * 2, plugin))

        logging.debug('')
        logging.debug("{}Removing plugins...".format(SPACE * 2))
        for plugin in unknownPlugins:
            logging.debug("{}Removing '{}'...".format(SPACE * 3, plugin))
            try:
                mc.unknownPlugin(plugin, remove=True)
            except Exception:
                traceback.print_exc()
        logging.debug('Scene was cleaned from Unknown plugins.')

    else:
        logging.debug('No Unknown plugins found in the scene.')


# Selection -------------------------------------------------------------------
def get_selection(long_name=True):
    selected_items = mc.ls(selection=True, long=long_name)
    return selected_items


def reorient_items(items):
    logger = logging.getLogger("smks_core.maya")
    if not items:
        logger.warning(
            'Please select at least 2 items to reorient (target, and aiming).')
        return False

    # Reorient
    items_amount = len(items)
    if items_amount < 2 or items_amount > 3:
        logger.warning(
            'Wrong amount of items {}'.format(items_amount))
        return False

    target_item = items[0]
    item_to_reorient = items[1]

    # Set default aim and up settings
    settings = {
        'aimVector': [1.0, 0.0, 0.0],
        'upVector': [0.0, 1.0, 0.0]
    }

    # If 3 items were provided for the reorient, the third item is considered
    # as an up object and settings dict is updated accordingly
    if items_amount == 3:
        up_item = items[2]
        settings['worldUpType'] = 'object'
        settings['worldUpObject'] = up_item

    logger.debug(
        "mc.aimConstraint('{}', '{}', **{})"
        .format(target_item, item_to_reorient, str(settings)))

    # Create constraint
    aim_constraint = mc.aimConstraint(
        target_item, item_to_reorient, **settings)
    logger.info('aim_constraint: {}'.format(aim_constraint))
    mc.delete(aim_constraint)

    logger.info(
        'Looking for item_to_reorient ({}) type...'.format(item_to_reorient))
    item_type = mc.objectType(item_to_reorient)
    logger.info(
        'item_type ({}).'.format(item_type))
    if item_type == 'joint':
        logger.info(
            "Freezing joint ({})'s rotates...".format(item_to_reorient))
        mc.makeIdentity(item_to_reorient, apply=True)
    return item_to_reorient


def get_namespaces():
    return mc.namespaceInfo(listOnlyNamespaces=True, r=False)


def check_namespace(namespace):
    return mc.namespace(exists=namespace)


def delete_namespace(namespace):
    """Delete given namespace (and its content) from the scene."""
    if mc.namespaceInfo(currentNamespace=True) == namespace:
        mc.namespace(setNamespace=':')

    mc.namespace(
        deleteNamespaceContent=True, removeNamespace=namespace)


def offset_time_range(offset_value):
    mc.undoInfo(openChunk=True)
    try:
        for param in (
                'minTime',
                'maxTime',
                'animationStartTime',
                'animationEndTime'):
            value = mc.playbackOptions(**{'query': True, param: True})
            mc.playbackOptions(**{param: value + offset_value})
    except Exception:
        traceback.print_exc()
    mc.undoInfo(closeChunk=True)


def get_empty_layers():
    layers = mc.ls(typ='displayLayer')
    empty_layers = []
    if layers:
        logging.debug('scene has {} display layers:'.format(len(layers)))
        for layer in layers:
            logging.debug('{}- {}'.format(SPACE, layer))
            members = mc.editDisplayLayerMembers(layer, query=True)
            if members:
                logging.debug('{}{} members'.format(SPACE * 2, len(members)))
            else:
                logging.debug('{} no member'.format(SPACE * 2))
                empty_layers.append(layer)
    return empty_layers


def delete_empty_layers():
    empty_layers = get_empty_layers()
    for layer in empty_layers:
        logging.debug('deleting layer: {}...'.format(layer))
        try:
            mc.delete(layer)
        except Exception as e:
            print 'Exception: {}'.format(e)


def open_chunk():
    """
    Open an undo chunk.

    This allows user to undo all the rigging in a single Undo command
    """
    logging.debug(
        '\n{0}\nOpening rig_eye Undo Chunk\n{0}'.format('-' * 80))
    mc.undoInfo(openChunk=True)


def close_chunk():
    """
    Close an undo chunk.

    This allows user to undo all the rigging in a single Undo command
    """
    logging.debug(
        '\n{0}\nClosing rig_eye Undo Chunk\n{0}'.format('-' * 80))
    mc.undoInfo(closeChunk=True)


def lock_node(item, state):
    logging.debug("setting lock state '{}' to item: {}".format(state, item))
    if not mc.objExists(item):
        raise RuntimeError('item {} does not exist.'.format(item))
    action = '{}lock'.format((1 - state) * 'un')
    logging.debug('action: {}'.format(action))
    if mc.lockNode(item, q=True)[0] is state:
        logging.debug('item {} was already {}ed'.format(
            item, action))
    else:
        logging.debug('{}ing item {}...'.format(action, item))
        mc.lockNode(item, lock=state)


def lock_nodes(items, state):
    for item in items:
        lock_node(item, state)


def maya_version():
    return mc.about(version=True).split(' ', 1)[0]
