from smks_core.src.logging.singletons import LOGGER

from smks_core.src.maya.decorators import undoable

from smks_core.src.pymonk.core.maya.limbs.attributes.limb_attributes import LimbAttribute
from smks_core.src.pymonk.core.maya.maya_limbs.maya_limb import MayaLimb
from smks_core.src.pymonk.models.pymonk_model import PymonkModel

from smks_core.src.qt.decorators import show_error_dialog


class PymonkModelController:
    def __init__(self, model):
        self._model = model

    @property
    def model(self) -> PymonkModel:
        return self._model

    @property
    def ui_side(self):
        return self.model.ui_side

    @property
    def ui_naming_convention_name(self):
        return self.model.ui_naming_convention_name

    @property
    def constraint_msh_grp(self):
        return self.model.constraint_msh_grp

    @property
    def create_fly(self):
        return self.model.create_fly

    @property
    def create_cog(self):
        return self.model.create_cog

    @property
    def memory_locs(self):
        return self.model.memory_locs

    @property
    def delete_protected_groups(self):
        return self.model.delete_protected_groups

    @property
    def delete_memory_locs(self):
        return self.model.delete_memory_locs

    @property
    def from_side(self):
        return self.model.from_side

    @property
    def mirror_from_side(self):
        return self.model.from_side

    @undoable
    @show_error_dialog
    def create_limb_mod(self):
        """
        Build the mod of target PymelLimb
        """
        self.close_node_editor()
        self.model.limbs.target_limb_model.build_mod()

    @show_error_dialog
    def build_limb_rig(self):
        self._asset_build.build_limb_rig(self.model.limbs.target_limb_model)

    def _connect_selected_anims(self, pymonk_type):
        target_limb = MayaLimb(self.model.limbs.target_limb_model)
        selected_anims = self.maya_controller.selected_controllers
        LOGGER.info(f'Connecting {len(selected_anims)}...')
        target_limb.connect_anims(selected_anims, pymonk_type)

    def _reset_connected_anims(self, pymonk_type):
        LOGGER.info(f'self.model.limbs.target_limb_model'
                    f': {self.model.limbs.target_limb_model}')
        target_limb = MayaLimb(self.model.limbs.target_limb_model)
        LOGGER.info(f'Resetting {pymonk_type}...')
        target_limb.elements.disconnect(pymonk_type)
        target_limb.attribute.reset_multi_attr(pymonk_type)

    def connect_selected_anims_as_fk(self):
        self._connect_selected_anims(LimbAttribute.FK_ANIMS)

    def connect_selected_anims_as_ik(self):
        self._connect_selected_anims(LimbAttribute.IK_ANIMS)

    def connect_selected_anims_as_leader(self):
        LOGGER.info(f'self.model.limbs.target_limb_model: '
                    f'{self.model.limbs.target_limb_model}')
        self._connect_selected_anims(LimbAttribute.LEADER_ANIMS)

    def connect_selected_anims_as_follower(self):
        LOGGER.info(f'self.model.limbs.target_limb_model: '
                    f'{self.model.limbs.target_limb_model}')
        self._connect_selected_anims(LimbAttribute.MICRO_ANIMS)

    def reset_connected_fk_anims(self):
        self._reset_connected_anims(LimbAttribute.FK_ANIMS)

    def reset_connected_ik_anims(self):
        self._reset_connected_anims(LimbAttribute.IK_ANIMS)

    def reset_connected_leader_anims(self):
        self._reset_connected_anims(LimbAttribute.LEADER_ANIMS)

    def reset_connected_follower_anims(self):
        self._reset_connected_anims(LimbAttribute.MICRO_ANIMS)

    def set_constraint_msh_grp_state(self, state):
        """
        Set the private attribute self._constraint_msh_grp. Can be used as an
        update callback by a user interface.
        :param state: set to True if you want the msh_grp to be constrained
        by the fly anim controller (bool).
        """
        self.model.constraint_msh_grp = state
        LOGGER.info(f'self.model.constraint_msh_grp: '
                    f'{self.model.constraint_msh_grp}')

    def set_create_fly_state(self, state):
        """
        Set the private attribute self._constraint_msh_grp. Can be used as an
        update callback by a user interface.
        :param state: set to True if you want the msh_grp to be constrained
        by the fly anim controller (bool).
        """
        self.model.create_fly = state

    @show_error_dialog
    def delete_target_limbs_guides(self):
        """
        Delete given limb's guide
        """
        self.delete_limb_guides(self.model.limbs.target_limb)
