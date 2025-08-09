import traceback

from maya import cmds as mc

from smks_core.src.python.lists import as_list


# from smks_core.src.python import as_list


def wipe_plugins():
    unknownPlugins = mc.unknownPlugin(q=True, list=True)
    if unknownPlugins:
        for plugin in unknownPlugins:
            try:
                mc.unknownPlugin(plugin, remove=True)
            except Exception:
                traceback.print_exc()


def load_plugin(plugin_list):
    if not plugin_list:
        raise RuntimeError(
            'Expected plugin list argument, got: {}'.format(plugin_list))
    plugin_list = as_list(plugin_list)
    for plugin in plugin_list:
        if not mc.pluginInfo(plugin, q=True, loaded=True):
            try:
                mc.loadPlugin(plugin, quiet=True)
            except Exception as e:
                print(e)
                return
