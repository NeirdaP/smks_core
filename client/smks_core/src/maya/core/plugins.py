import traceback

from maya import cmds

from smks_core.src.smks_utils.python.lists import as_list


def wipe_plugins():
    unknownPlugins = cmds.unknownPlugin(q=True, list=True)
    if unknownPlugins:
        for plugin in unknownPlugins:
            try:
                cmds.unknownPlugin(plugin, remove=True)
            except Exception:
                traceback.print_exc()


def load_plugin(plugin_list):
    if not plugin_list:
        raise RuntimeError(
            'Expected plugin list argument, got: {}'.format(plugin_list))
    plugin_list = as_list(plugin_list)
    for plugin in plugin_list:
        if not cmds.pluginInfo(plugin, q=True, loaded=True):
            try:
                cmds.loadPlugin(plugin, quiet=True)
            except Exception as e:
                print(e)
                return
