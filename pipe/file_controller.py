import os
from smks_core.logging import LOGGER, Indent
from smks_core.pipe import path_tools
from maya import cmds as mc
from smks_core.pipe import lib as pipe_lib
from supa.lib.py_tools.qt import lib
from supa.lib.py_tools.qt import qt_tools as qtl


class PaletteController(object):
    def __init__(self):
        super(PaletteController, self).__init__()

    @staticmethod
    def get_color_from_path(path, enabled, indent=0):
        ind = Indent(indent)
        if enabled:
            LOGGER.debug('Checking if path exists...')
            LOGGER.debug('{}path: {}'.format(ind.nt(1), path))

            exists = path_tools.check_file_exists(path)
            LOGGER.debug('{}exists: {}'.format(ind.nt(1), exists))
            if exists:
                LOGGER.debug('Returning Green Palette')
                return lib.GREEN
            else:
                LOGGER.debug('Returning Red Palette')
                return lib.RED
        else:
            LOGGER.debug('Returning Grey Palette')
            return lib.GREY


class PathController(PaletteController):
    def __init__(self):
        super(PathController, self).__init__()

        self._default_file_path = None
        self._scene_type = ''
        self._version = ''
        self._user_file_path = None

    @property
    def view(self):
        return self._view

    @property
    def item(self):
        return self._item

    @property
    def scene_type(self):
        return self._scene_type

    @property
    def version(self):
        return self._version

    @property
    def default_file_path(self):
        return self._default_file_path

    @property
    def user_file_path(self):
        return self._user_file_path

    @property
    def default_dirname(self):
        return os.path.dirname(self.default_file_path)

    @property
    def file_path(self):
        return self.view.file_path

    def _set_default_file_path(self):
        LOGGER.info('Setting default_file_path...')
        LOGGER.info(self.default_file_path)
        self.view.set_text(str(self.default_file_path))

    def _set_user_file_path(self):
        LOGGER.info('Setting user_file_path...')
        LOGGER.info(self.user_file_path)
        self.view.set_text(str(self.user_file_path))

    def reset(self):
        """
        Restore default file path
        """
        self._set_default_file_path()

    def browse(self):
        """
        Browse directory
        """
        file_filter = '*{}'.format(pipe_lib.SKIN_DATA_EXT)
        user_choice = mc.fileDialog2(
            startingDirectory=self.default_dirname, fileFilter=file_filter,
            fileMode=1)
        if user_choice:
            self._user_file_path = user_choice[0]
            self._set_user_file_path()

#  __        __          __            ___ ___       __   __   __
# |__) |  | |__) |    | /  `     |\/| |__   |  |__| /  \ |  \ /__`
# |    \__/ |__) |___ | \__,     |  | |___  |  |  | \__/ |__/ .__/
    def set_scene_type(self, scene_type):
        self._scene_type = scene_type

    def set_version(self, version_name):
        self._version = version_name


class TaskPathController(PathController):
    """
    Controller that updates a File Path Custom Widget from a given Kabaret task
    """

    def __init__(self):
        super(TaskPathController, self).__init__()

    def get_default_file_path(self):
        return path_tools.get_default_file_path(
            self.scene_type, version=self.version, item=self.item)


class XportPathController(PathController):
    """
    Controller that updates a File Path Custom Widget from a given Maya item
    """
    def __init__(self):
        super(XportPathController, self).__init__()
        self._view = qtl.FilePath(controller=self, label='Import Path')
        self.initialize()

    def initialize(self):
        """Initialize."""
        self.set_item(None)

    def get_default_file_path(self, item):
        LOGGER.info('Getting path from item: \'{}\''.format(item))
        # return path_tools.get_default_file_path(
        #     self.scene_type, version=self.version, item=item)
        dvfp = path_tools.get_default_versionned_file_path(
            self.scene_type, version=self.version, item=item)
        LOGGER.info('default_versionned_file_path: {}'.format(dvfp))
        return dvfp

    def set_item(self, item):
        self._item = item
        # self.update_default_file_path_line(self._item)
        if self.item is not None:
            self._default_file_path = self.get_default_file_path(item)
        LOGGER.info('self._default_file_path: {}'.format(
            self._default_file_path))
        self._set_default_file_path()
