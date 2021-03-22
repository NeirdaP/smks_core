"""Scene Module."""
import sys
import traceback
import maya.cmds as mc
import pymel.core as pm
import maya.mel
import logging
from smks_core.utils.python import list_tools
from . import decorators


SPACE = ' ' * 4


#                             ___  __   __     __
# |\/|  /\  \ /  /\     \  / |__  |__) /__` | /  \ |\ |
# |  | /~~\  |  /~~\     \/  |___ |  \ .__/ | \__/ | \|
#
def maya_version():
    return mc.about(version=True).split(' ', 1)[0]


#  __     __   __
# |  \ | /__` |__) |     /\  \ /
# |__/ | .__/ |    |___ /~~\  |
#
def mPrint(message):
    sys.stdout.write(message + '\n')


#                  ___
# |\ |  /\   |\/| |__
# | \| /~~\  |  | |___
#
def get_scene_full_path():
    return mc.file(q=True, sn=True)


#  __             __             __
# |__) |    |  | / _` __ | |\ | /__`
# |    |___ \__/ \__>    | | \| .__/
#
def load_plugin(plugin_list):
    if not plugin_list:
        raise RuntimeError(
            'Expected plugin list argument, got: {}'.format(plugin_list))
    plugin_list = list_tools.as_list(plugin_list)
    for plugin in plugin_list:
        if not mc.pluginInfo(plugin, q=True, loaded=True):
            try:
                mc.loadPlugin(plugin, quiet=True)
            except Exception as e:
                print e
                return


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


#  __   ___       ___  __  ___    __
# /__` |__  |    |__  /  `  |  | /  \ |\ |
# .__/ |___ |___ |___ \__,  |  | \__/ | \|
#
def get_selection(long_name=True):
    selected_items = mc.ls(selection=True, long=long_name)
    return selected_items


#                  ___  __   __        __   ___  __
# |\ |  /\   |\/| |__  /__` |__)  /\  /  ` |__  /__`
# | \| /~~\  |  | |___ .__/ |    /~~\ \__, |___ .__/
#
def get_namespaces():
    return mc.namespaceInfo(listOnlyNamespaces=True, r=False)


def check_namespace(namespace):
    return mc.namespace(exists=namespace)


def delete_namespace(namespace):
    """
    Delete given namespace (and its content) from the scene.

    :return: None
    :rtype: None
    """
    if mc.namespaceInfo(currentNamespace=True) == namespace:
        mc.namespace(setNamespace=':')

    mc.namespace(
        deleteNamespaceContent=True, removeNamespace=namespace)


# ___          ___
#  |  |  |\/| |__
#  |  |  |  | |___
#
@decorators.undoable
def offset_time_range(offset_value):
    for param in (
            'minTime',
            'maxTime',
            'animationStartTime',
            'animationEndTime'):
        value = mc.playbackOptions(**{'query': True, param: True})
        mc.playbackOptions(**{param: value + offset_value})


#                ___  __   __
# |     /\  \ / |__  |__) /__`
# |___ /~~\  |  |___ |  \ .__/
#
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


#            __   __
# |  | |\ | |  \ /  \
# \__/ | \| |__/ \__/
#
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


#       __   __        __
# |    /  \ /  ` |__/ /__`
# |___ \__/ \__, |  \ .__/
#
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


#  __   __   ___       ___     __   __       ___  ___      ___
# /__` /  ` |__  |\ | |__     /  ` /  \ |\ |  |  |__  |\ |  |
# .__/ \__, |___ | \| |___    \__, \__/ | \|  |  |___ | \|  |
#
def get_all_transforms():
    """
    Get all transforms

    :return: a list of all scene transform nodes
    :rtype: List
    """
    return mc.ls(type='transform')


def delete_unused_nodes():
    logging.debug('Looking for unused nodes in the scene...')
    maya.mel.eval('MLdeleteUnused;')
    return 0


def get_multiple_shaped_items(items=[]):
    multiple_shaped_items = []
    if not items:
        items = pm.ls(type='transform')
    print len(items)
    for item in items:
        shapes = item.getShapes()
        if len(shapes) > 1:
            multiple_shaped_items.append(item)

    for item in multiple_shaped_items:
        print str(item)
    return multiple_shaped_items


def get_pynode_item(item_name):
    """
    Get a PyNode instance from given item name. return type depends on the
    original maya type of item

    :return: A PyNode instance of given item
    :rtype: pm.PyNode
    """
    return pm.PyNode(item_name)
