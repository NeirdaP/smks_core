# Standard Libraries
from pathlib import Path

# Pymel
import pymel.core as pm

# Core - Maya
from smks_core.src.maya.decorators import undoable
from smks_core.src.maya.core.maya_selection_order_facade import (
    MayaSelectionOrderFacade)
from smks_core.src.maya.core.nodes.attributes.reset_utils import reset_item_attrs

# Core - Pymel
from smks_core.src.pymel.core.nodes.selection import select_items
from smks_core.src.pymel.core.animation_utils import mirror_items_attrs

# Local Relative Imports
from .maya_pymel_scene_context import MayaPymelSceneContext
from .skinning_view_facade import SkinningViewFacade


class MayaRiggingFacade(MayaSelectionOrderFacade):
    """
    Maya Scene Controller that adds rigging functions such as null creation
    methods.
    """
    #  __  ___      ___    __            ___ ___       __   __   __
    # /__`  |   /\   |  | /  `     |\/| |__   |  |__| /  \ |  \ /__`
    # .__/  |  /~~\  |  | \__,     |  | |___  |  |  | \__/ |__/ .__/
    def __init__(self):
        super().__init__()
        self._skinning_facade = SkinningViewFacade()
        self._maya_scene = MayaPymelSceneContext()

    @property
    def skinning_facade(self):
        return self._skinning_facade

    @property
    def selected_items(self):
        return self._maya_scene.selected_items

    @property
    def selected_transforms(self):
        return self._maya_scene.selected_transforms

    @staticmethod
    @undoable
    def reset_anim_controller(anim_controller: str, user_attr_exceptions=None):
        reset_item_attrs(anim_controller, user_attr_exceptions)

    @staticmethod
    @undoable
    def mirror_anim_controllers(anim_controllers):
        mirror_items_attrs(anim_controllers)

    @staticmethod
    @undoable
    def point_switch_anim_controller(anim_controller, index):
        matrix = pm.xform(anim_controller, q=True, ws=True, matrix=True)
        anim_controller.point_leader.set(index)
        pm.xform(anim_controller, ws=True, matrix=matrix)

    def export_skin_weights_on_items(self, items, skin_data_directory: Path):
        """
        Export skin weights from all the selected deformable items to a
        corresponding Json file.
        Note: Shapeless transforms such as groups will be Automatically
        ignored.
        """
        self.skinning_facade.export_skin_weights_from_items(
                items, skin_data_directory)
        self.skinning_facade.add_geometries_to_all_skin_set(items)
        select_items(items)

    def export_skin_weights_from_selected(self, skin_data_directory: Path):
        """
        Export skin weights from all the selected deformable items to a
        corresponding Json file.
        Note: Shapeless transforms such as groups will be Automatically
        ignored.
        """
        self.export_skin_weights_on_items(
                self.skinning_facade.selected_skinned_items,
                skin_data_directory)

    def import_skin_weight_on_items(self, items, skin_data_directory: Path):
        """
        Import skin weights from all the selected deformable items into a
        corresponding Json file.
        Note: Shapeless transforms such as groups will be Automatically
        ignored.
        """
        self.skinning_facade.import_skin_weight_on_items(items,
                                                         skin_data_directory)
        # self.add_geometries_to_all_skin_set(self.selected_skinned_items)
        select_items(items)

    def import_skin_weight_on_selected(self, skin_data_directory: Path):
        """
        Import skin weights from all the selected deformable items into a
        corresponding Json file.
        Note: Shapeless transforms such as groups will be Automatically
        ignored.
        """
        self.import_skin_weight_on_items(
                self.skinning_facade.selected_skinned_items,
                skin_data_directory)
