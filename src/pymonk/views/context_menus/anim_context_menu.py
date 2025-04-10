from qtpy.QtWidgets import QAction

from smks_core.src.python.time import measure_elapsed_time
from smks_core.src.pymonk.views.context_menus.limb_context_menus import _AbstractLimbMenu


class AnimAnimateMenu(_AbstractLimbMenu):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    @measure_elapsed_time
    def set_controller(self, controller):
        super().set_controller(controller)
        assert self.controller, f'Expected a self.controller, got: ' \
                                f'{self.controller}.'
        assert self.model, 'Please set a models using set_model() method first.'

        self.controller.set_hovered_as_target()

        # Menu title ----------------------------------------------------------
        title = controller.anim.nodeName()

        title_action = QAction(title.capitalize(), self)
        title_action.setEnabled(False)  # To make it non-selectable
        font = title_action.font()
        font.setBold(True)
        font.setPointSize(14)
        title_action.setFont(font)
        self.addAction(title_action)
        self.addSection('')
        # ---------------------------------------------------------------------

        # Menu content
        action_settings = ((controller.show, 'show'),
                           (controller.hide, 'hide'),
                           (controller.reset, 'reset'))

        action_settings = list(action_settings)
        self._add_actions(action_settings)

        control_attrs_dict = controller.get_control_attrs()
        if not control_attrs_dict:
            return

        callbacks = {'point': controller.point_switch,
                     'orient': controller.orient_switch,
                     'parent': controller.parent_switch}

        constraint_switch_action_settings = []
        for constraint_type, control_attr_sub_dict in control_attrs_dict.items():
            if len(control_attr_sub_dict) > 1:
                raise ValueError(f'Expected only one control_attr for '
                                 f'constraint_type {constraint_type}, '
                                 f'got: {len(control_attr_sub_dict)}')
            for control_attr, choices in control_attr_sub_dict.items():
                constraint_switch_action_settings.append(
                    (
                        callbacks.get(constraint_type),
                        f'{constraint_type}_switch', choices
                    )
                )

        self._add_constraint_switch_actions(constraint_switch_action_settings)
        # ---------------------------------------------------------------------
