# Qtpy
from qtpy.QtWidgets import QMenu

# Core - Python
from smks_core.src.smks_utils.python.functions import (get_nice_name_from_function,
                                                       get_tool_tip_from_function)

# Core - Qt
from smks_core.src.qt.widgets.icons.smart_icon import SmartIcon


class ContextMenu(QMenu):
    def __init__(self, parent=None):
        super().__init__(parent=parent)
        self._controller = None
        self.setToolTipsVisible (True)

    @property
    def controller(self):
        return self._controller

    def set_controller(self, controller):
        raise DeprecationWarning('Please stop using')
        self._controller = controller

    def _add_actions(self, action_settings):
        """
        Add either sections or actions to the QMenu, based on given
        action_settings.
        Args:
            action_settings:
        """
        for setting_element, icon_name in action_settings:
            icon = SmartIcon(icon_name)
            if isinstance(setting_element, str):
                label = setting_element
                self.addSection(icon, label)
            else:
                callback = setting_element
                nice_name = get_nice_name_from_function(callback)
                self.addAction(icon, nice_name, callback)
                action = self.actions()[-1]
                tooltip = get_tool_tip_from_function(callback)
                action.setToolTip(tooltip)

    def _add_constraint_switch_actions(self, constraint_switch_action_settings):
        """
        Creates a QAction with a sub QMenu attached and Sub QActions for every
        possible choice of the original enum attribute.
        """

        for callback, icon_name, choices in constraint_switch_action_settings:

            assert isinstance(icon_name, str), (f'Expected str icon_name, got '
                                                f'{icon_name} of type: '
                                                f'{type(icon_name)}.')
            assert isinstance(choices, dict), (f'Expected (EnumDict) choices, '
                                               f'got {choices} of type: '
                                               f'{type(choices)}.')

            icon = SmartIcon(icon_name)
            if isinstance(callback, str):
                self.addSection(icon, callback)
            else:
                self.addAction(icon, get_nice_name_from_function(callback), callback)
                action = self.actions()[-1]
                tooltip = get_tool_tip_from_function(callback)
                if tooltip:
                    action.setToolTip(tooltip)
                sub_menu = SubContextMenu()
                action.setMenu(sub_menu)

                for key, index in choices.items():
                    sub_menu.add_sub_action(lambda x=index, y=key: callback(x, y),
                                            icon_name,
                                            label=f'Switch to {key}',
                                            tooltip=f'Switch to {key}')


class SubContextMenu(ContextMenu):
    """Sub Context Menu meant to be used with multiple choice space switch enum functions"""

    def add_sub_action(self, callback, icon_name, label='', tooltip=''):
        icon = SmartIcon(icon_name)
        if isinstance(callback, str):
            self.addSection(icon, callback)
        else:
            if not label:
                label = get_nice_name_from_function(callback)
            self.addAction(icon, label, callback)
            action = self.actions()[-1]
            if tooltip:
                tooltip.strip()
                action.setToolTip(tooltip)
