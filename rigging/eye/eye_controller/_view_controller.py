from smks_core import naming_conventions
from smks_core.logging import LOGGER
from smks_core.utils.maya import exceptions as maya_exceptions
from smks_core.utils.maya import uvs
from supa.lib.py_tools.features.rig_eye.view.mod_view import EyeModDialog
from supa.lib.py_tools.features.rig_eye.view.rig_view import EyeRigDialog
from supa.lib.py_tools.features.rig_eye.view.dev_view import EyeDevDialog
from supa.lib.py_tools.qt import smart_dialogs


class ViewController(object):
    def __init__(self):
        super(ViewController, self).__init__()
        self.view = None

    #         ___          __   __   __   __   ___  __  ___    ___  __
    # \  / | |__  |  |    |__) |__) /  \ |__) |__  |__)  |  | |__  /__`
    #  \/  | |___ |/\|    |    |  \ \__/ |    |___ |  \  |  | |___ .__/
    @property
    def create_cornea(self):
        return self.view.create_cornea

    @property
    def create_eyeball(self):
        return self.view.create_eyeball

    @property
    def create_iris(self):
        return self.view.create_iris

    @property
    def create_pupil(self):
        return self.view.create_pupil

    @property
    def selected_center_item(self):
        LOGGER.debug('Returning selected_center_item: {}'.format(
            self.view.center))
        if self.view.center == '':
            return None
        else:
            return self.view.center

    @property
    def selected_tip_item(self):
        LOGGER.debug('Returning selected_tip_item: {}'.format(
            self.view.tip))
        if self.view.tip == '':
            return None
        else:
            return self.view.tip

    @property
    def selected_side(self):
        LOGGER.debug('Returning selected_tip_item: {}'.format(
            self.view.side))
        if self.view.side == '':
            return None
        else:
            return self.view.side

    #  __   __              ___  ___           ___ ___       __   __   __
    # |__) |__) | \  /  /\   |  |__      |\/| |__   |  |__| /  \ |  \ /__`
    # |    |  \ |  \/  /~~\  |  |___     |  | |___  |  |  | \__/ |__/ .__/

    #  __        __          __            ___ ___       __   __   __
    # |__) |  | |__) |    | /  `     |\/| |__   |  |__| /  \ |  \ /__`
    # |    \__/ |__) |___ | \__,     |  | |___  |  |  | \__/ |__/ .__/
    def create_view(self, view_type):
        VIEWS = {'mod': EyeModDialog, 'rig': EyeRigDialog, 'dev': EyeDevDialog}
        self.view = VIEWS.get(view_type)(self)
        self.view.show()

    def create_mod_view(self):
        self.create_view('mod')

    def create_rig_view(self):
        self.create_view('rig')

    def create_dev_view(self):
        self.create_view('dev')

    def check_naming_convention(self):
        LOGGER.info('self.selected_naming_convention:')
        LOGGER.info(self.selected_naming_convention)
        LOGGER.info('type:')
        LOGGER.info(type(self.selected_naming_convention))
        LOGGER.info('check:')
        naming_conventions.check_convention(self.selected_naming_convention)

    def get_source_shape(self, source_msh):
        """
        :return: source shape for UV transfert
        :rtype: nt.Mesh
        """
        try:
            source_shape = uvs.get_valid_source_shape(source_msh)
        except maya_exceptions.TooManyShapesError as e:
            self._choice_dialog = smart_dialogs.ChoiceDialog(
                message=e.message, items=e.shapes)
            if self._choice_dialog.exec_():
                source_shape = self._choice_dialog.user_choice
                LOGGER.info('source_shape: {}'.format(source_shape))
        LOGGER.info('Returning source_shape: {} ({})'.format(
            source_shape, type(source_shape)))
        if not source_shape:
            raise RuntimeError(
                'Unable to get any source_shape from source_msh {}'.format(
                    source_msh))
        return source_shape

    def get_destination_shapes(self, dest_meshes):
        destination_shapes = []
        for dest_msh in dest_meshes:
            try:
                destination_shape = uvs.get_valid_dest_shape(dest_msh)
                destination_shapes.append(destination_shape)
            except maya_exceptions.TooManyShapesError as e:
                self._choice_dialog = smart_dialogs.ChoiceDialog(
                    message=e.message, items=e.shapes)
                if self._choice_dialog.exec_():
                    destination_shape = self._choice_dialog.user_choice
                    LOGGER.info('destination_shape: {}'.format(
                        destination_shape))
                    destination_shapes.append(destination_shape)

        LOGGER.info('Returning destination_shapes: {} ({})'.format(
            destination_shapes, type(destination_shapes)))
        if not destination_shapes:
            raise RuntimeError(
                'Unable to get any destination_shape from dest_msh {}'.format(
                    dest_msh))
        return destination_shapes

    def _set_current_eye_loc(self, eye_loc):
        self.view.set_current_eye_loc(eye_loc)
        # self.view.update_model_label()

    def _update_view_model(self):
        LOGGER.info('Checking view type...')
        LOGGER.info('self.view: {}'.format(type(self.view)))
        if isinstance(self.view, EyeDevDialog):
            LOGGER.info('View is EyeDevDialog! Updating model label...')
            self.view.update_eye_loc_model()
