import pymel.core as pm

from smks_core.src.linguistics.english.morphology.plural import plural
from smks_core.src.logging import LOGGER
from smks_core.src.maya.animation.helpers import mirror_items_attrs
from smks_core.src.maya.animation.pymel import reset_item_attrs
from smks_core.src.maya.decorators import undoable
from smks_core.src.maya.facades.maya_scene_facade import MayaSceneFacade
from smks_core.src.maya.facades.skinning_facade import SkinningFacade
from smks_core.src.maya.models.scene_model import MayaSceneModel
from smks_core.src.maya.nodes.dag.hierarchy import add_nulls
from smks_core.src.maya.rigging.connections import (select_in_msh,
                                                    select_out_msh,
                                                    connect_meshes)
from smks_core.src.maya.rigging.squash import create_squash
from smks_core.src.maya.rigging.utils import add_cancel_nulls
from smks_core.src.maya.selection.pymel import (select_items,
                                                get_selected_transforms)


class MayaRiggingModel(MayaSceneModel):
    """
    Maya Scene Controller that adds rigging functions such as null creation
    methods.
    """
    #  __  ___      ___    __            ___ ___       __   __   __
    # /__`  |   /\   |  | /  `     |\/| |__   |  |__| /  \ |  \ /__`
    # .__/  |  /~~\  |  | \__,     |  | |___  |  |  | \__/ |__/ .__/
    def __init__(self):
        super().__init__()
        self._skinning_facade = SkinningFacade()
        self._maya_scene = MayaSceneFacade()

    @property
    def selected_items(self):
        return self._maya_scene.selected_items

    @property
    def selected_transforms(self):
        return self._maya_scene.selected_transforms

    def add_squash(self):
        """Add Squash controller above selected item."""
        for transform in self.selected_transforms:
            create_squash(transform)

    @staticmethod
    @undoable
    def reset_anim_controller(anim_controller):
        reset_item_attrs(anim_controller)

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

    def select_in_mesh(self):
        select_in_msh(self.selected_transforms)

    def select_out_mesh(self):
        select_out_msh(self.selected_transforms)

    def connect_out_to_in_mesh(self):
        """
        Connect first selected mesh shape's outMesh attribute into the last
        selected mesh shape's inMesh attribute.
        :return:
        """
        source_msh, dest_msh = self.selected_transforms
        connect_meshes(source_msh, dest_msh)

    def export_skin_weights_from_selected(self):
        """
        Export skin weights from all the selected deformable items to a
        corresponding Json file.
        Note: Shapeless transforms such as groups will be Automatically ignored.
        """
        items = self._skinning_facade.selected_skinned_items
        self._skinning_facade.export_skin_weights_from_items(items)
        self._skinning_facade.add_geometries_to_all_skin_set(items)
        select_items(items)

    def import_skin_weight_on_selected(self):
        """
        Import skin weights from all the selected deformable items into a
        corresponding Json file.
        Note: Shapeless transforms such as groups will be Automatically ignored.
        """
        items = self._skinning_facade.selected_skinned_items
        self._skinning_facade.import_skin_weight_on_items(items)
        # self.add_geometries_to_all_skin_set(self.selected_skinned_items)
        select_items(items)
