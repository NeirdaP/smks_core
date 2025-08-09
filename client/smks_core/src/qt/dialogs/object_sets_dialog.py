from qtpy.QtWidgets import QVBoxLayout, QCheckBox

from smks_core.src.maya.rigging.automonk.character_sets import \
    create_character_sets
# from smks_core.src.maya import get_non_set_members_by_pattern
from smks_core.src.qt.dialogs.maya_widget import MayaWidget
# from smks_core.src.maya import \
#     (create_character_sets, additionnal_set, facial_additionnal_set, )
from smks_core.src.qt.widgets.buttons.smart_button import SmartButton
from smks_core.src.qt.widgets.icons.smart_icon import SmartIcon


class ObjectSetsDialogModel():
    def __init__(self):
        self.selected_object_type = []
        self.found_items = []
        self.full_scene = False


class ObjectSetsWidget(MayaWidget):
    # Make this unique enough if using it to clear previous instance!
    ui_name = 'Object_Sets_Dialog'

    def __init__(self):
        super().__init__()
        self._controller = None

        self.setLayout(QVBoxLayout())

        self.select_non_set_members_cb = QCheckBox('Select non-set Members')
        self.layout().addWidget(self.select_non_set_members_cb)
        self.buttons = []
        for icon_name in (None,
                          None,
                          None,
                          None,
                          'none'):
            if icon_name is None:
                icon_name = 'objectSet'
            self.buttons.append(SmartButton(icon=SmartIcon(icon_name)))
            self.layout().addWidget(self.buttons[-1])

    @property
    def select_non_set_members(self):
        return self.select_non_set_members_cb.isChecked()

    @property
    def patterns(self):
        return ('*anim', 'facial:*anim')

    @staticmethod
    def _create_skin_character_sets():
        """Create all_anim_set and all its children"""
        create_character_sets('skin')

    @staticmethod
    def _create_anim_character_sets():
        """Create all_anim_set and all its children"""
        create_character_sets('anim')

    def _get_non_set_members_by_pattern(self):
        """Get a list of non set members base on given name pattern"""
        get_non_set_members_by_pattern(patterns=self.patterns,
                                       select=self.select_non_set_members)

    def set_controller(self, controller):
        self._controller = controller
        for i, callback in enumerate([self._create_skin_character_sets,
                                      self._create_anim_character_sets,
                                      additionnal_set,
                                      facial_additionnal_set,
                                      self._get_non_set_members_by_pattern]):
            self.button[i].subscribe(callback)
