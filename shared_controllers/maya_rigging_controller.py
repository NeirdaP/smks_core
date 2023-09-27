import pymel.core as pm

from smks_core.logging import LOGGER

from smks_core.rigging import squash

from smks_core.rigging.rig_tools import add_nulls, add_cancel_nulls
from smks_core.rigging.reset_attributes import reset_item_attrs, \
    reset_items_attrs

from smks_core.shared_controllers.maya_scene_controller import \
    MayaSceneController
from smks_core.utils.maya.decorators import undoable
from smks_core.utils.python.list_tools import plural
from supa.lib.py_tools.qt.decorators import notify_user


class MayaRiggingController(MayaSceneController):
    """
    Maya Scene Controller that adds rigging functions such as null creation
    methods.
    """

    @notify_user
    def create_nulls(self):
        """Create nulls above selected transforms."""
        selected_transforms = self.selected_transforms
        nulls = add_nulls(selected_transforms)
        LOGGER.info(f"Created {len(nulls)} null{plural(nulls)} from"
                    f" {len(selected_transforms)} selected transforms.")
        self.select_items(selected_transforms)

    @notify_user
    def create_cancel_nulls(self):
        """
        Create cancel nulls, that nullifies the item's transformation above
        selected transforms.
        """
        selected_transforms = self.selected_transforms
        nulls = add_cancel_nulls(selected_transforms)
        LOGGER.info(f"Created {len(nulls)} cancel_null"
                    f"{plural(nulls)} from "
                    f"{len(selected_transforms)} selected_transforms")
        self.select_items(selected_transforms)

    @notify_user
    def add_squash(self):
        """Add Squash controller above selected item."""
        for transform in self.selected_transforms:
            squash.create_squash(transform)

    @staticmethod
    @undoable
    @notify_user
    def reset_anim_controller(anim_controller):
        reset_item_attrs(anim_controller)

    @staticmethod
    @undoable
    @notify_user
    def reset_anim_controllers(anim_controllers):
        reset_items_attrs(anim_controllers)

    @staticmethod
    @undoable
    @notify_user
    def point_switch_anim_controller(anim_controller, index):
        matrix = pm.xform(anim_controller, q=True, ws=True, matrix=True)
        anim_controller.point_leader.set(index)
        pm.xform(anim_controller, ws=True, matrix=matrix)

    @staticmethod
    @undoable
    @notify_user
    def orient_switch_anim_controller(anim_controller, index):
        matrix = pm.xform(anim_controller, q=True, ws=True, matrix=True)
        anim_controller.orient_leader.set(index)
        pm.xform(anim_controller, ws=True, matrix=matrix)

    @staticmethod
    @undoable
    @notify_user
    def parent_switch_anim_controller(anim_controller, index):
        matrix = pm.xform(anim_controller, q=True, ws=True, matrix=True)
        anim_controller.parent_leader.set(index)
        pm.xform(anim_controller, ws=True, matrix=matrix)
        # pm.setKeyframe()
