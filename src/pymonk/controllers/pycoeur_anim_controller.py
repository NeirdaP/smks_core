from smks_core.src.maya.rigging.constraint_switches import (
    get_control_attrs, parent_switch_anim_controller,
    orient_switch_anim_controller)
from smks_core.src.pymonk.controllers.pymonk_sub_controllers_manager import \
    PymonkSubControllersManager


class PycoeurAnimController(PymonkSubControllersManager):
    """
    Anim actions
    """
    def __init__(self, anim):
        import pymel.core as pm
        super().__init__()
        assert isinstance(anim, pm.nt.Transform), (f'Expected a transform, '
                                                   f'got: {anim}.')
        self._anim = anim
        self.message_widget = None

    @property
    def anim(self):
        return self._anim

    def show(self):
        """
        Select all limb's controllers
        """
        self.maya_controller.show_hidden(self.anim)
        self.message(f'Showed animation controllers: {self.anim}.')

    def hide(self):
        """
        Set limb to ik mode
        """
        self.maya_controller.hide(self.anim)
        self.message(f'Hid animation controllers: {self.anim}.')

    def reset(self):
        """
        Reset the limb's controllers
        """
        self.maya_controller.reset_anim_controller(self.anim)
        self.message(f'Reset controller: {self.anim}.')

    def get_control_attrs(self):
        return get_control_attrs(self.anim)

    def point_switch(self, index, label):
        """
        Reset the limb's controllers
        """
        self.maya_controller.point_switch_anim_controller(self.anim, index)
        self.message(f'{self.anim} is now placed like {label}')
        self.message_widget.show()
        self.message_widget.center_message()

    def orient_switch(self, index, label):
        """
        Reset the limb's controllers
        """
        anim = self.anim
        orient_switch_anim_controller(str(anim), index)
        self.message(f'{anim} is now oriented like {label}')
        self.message_widget.show()
        self.message_widget.center_message()

    def parent_switch(self, index, label):
        """
        Reset the limb's controllers
        """
        anim = self.anim
        parent_switch_anim_controller(str(anim), index)
        self.message(f'{anim} is now parented to {label}')
        self.message_widget.show()
        self.message_widget.center_message()
