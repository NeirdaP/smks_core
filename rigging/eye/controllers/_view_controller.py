import logging
from supa.lib.py_tools.qt.dialogs.eye_mod_dialog import EyeModDialog
from supa.lib.py_tools.qt.dialogs.eye_rig_dialog import EyeRigDialog
from smks_core.rigging import naming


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
        # return self.create_cornea_check_box.isChecked()

    @property
    def create_eyeball(self):
        return self.view.create_eyeball
        # return self.create_eyeball_check_box.isChecked()

    @property
    def create_iris(self):
        return self.view.create_iris
        # return self.create_iris_check_box.isChecked()

    @property
    def create_pupil(self):
        return self.view.create_pupil
        # return self.create_pupil_check_box.isChecked()

    @property
    def selected_center_item(self):
        logging.debug('Returning selected_center_item: {}'.format(
            self.view.center))
        return self.view.center

    @property
    def selected_tip_item(self):
        logging.debug('Returning selected_tip_item: {}'.format(
            self.view.tip))
        return self.view.tip

    @property
    def selected_side(self):
        logging.debug('Returning selected_tip_item: {}'.format(
            self.view.side))
        return self.view.side

    def _set_selected_eye_loc(self, eye_loc):
        self._selected_eye_loc = eye_loc
        logging.debug('self._selected_eye_loc: {}'.format(
            self._selected_eye_loc))
        self.view.set_selected_eye_loc(self._selected_eye_loc)

    #  __        __          __            ___ ___       __   __   __
    # |__) |  | |__) |    | /  `     |\/| |__   |  |__| /  \ |  \ /__`
    # |    \__/ |__) |___ | \__,     |  | |___  |  |  | \__/ |__/ .__/
    def create_mod_view(self):
        self.view = EyeModDialog(self)
        self.view.show()

    def create_rig_view(self):
        self.view = EyeRigDialog(self)
        self.view.show()

    def check_naming_convention(self):
        logging.info('self.selected_naming_convention:')
        logging.info(self.selected_naming_convention)
        logging.info('type:')
        logging.info(type(self.selected_naming_convention))
        logging.info('check:')
        naming.check_convention(self.selected_naming_convention)
