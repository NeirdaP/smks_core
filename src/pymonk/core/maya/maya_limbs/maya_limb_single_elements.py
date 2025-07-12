from typing import Optional, Tuple

from pymel.core.nodetypes import Transform, Joint, ObjectSet

from smks_core.src.logging.singletons import LOGGER
from smks_core.src.maya.nodes.rigging.enums import RigDagType
from smks_core.src.maya.naming_conventions.maya_naming_convention import (
    MayaNamingConvention)
from smks_core.src.maya.naming_conventions.utils import get_convention
from smks_core.src.pymonk.core.exceptions.limb_models import (
    MissingLimbModelAttributeError)
from smks_core.src.pymonk.core.exceptions.limbs.guides import BaseGuideError
from smks_core.src.pymonk.core.maya.limbs.attributes.limb_attributes import (
    LimbAttribute)
from smks_core.src.pymonk.core.maya.maya_limb_models.decorators import (
    unlock_model)
from smks_core.src.pymonk.core.maya.maya_limb_models.maya_limb_model import (
    MayaLimbModel)
from smks_core.src.pymonk.core.maya.maya_limb_models.naming import (
    get_unique_label)
from smks_core.src.pymonk.core.maya.maya_limbs.maya_limb_boolean_states import(
    MayaLimbBooleanStates)

from smks_core.src.python.object_types import check_type


class MayaLimbSingleElements(MayaLimbBooleanStates):
    @property
    def model(self) -> MayaLimbModel:
        check_type(self._model, MayaLimbModel)
        return self._model

    # @model.setter  # disabled
    # def model(self, model: MayaLimbModel):
    #     check_type(model, MayaLimbModel)
    #     self._model = model
    #     self._init_from_model()

    @property
    def namespace(self):
        return self.model.namespace()

    @property
    def unique_label(self) -> Optional[str]:
        """
        Returns: <limb_label><increment>
        """
        if self.model is None:
            return None
        return get_unique_label(self.limb_label, self.increment)

    @property
    def sided_unique_label(self) -> str:
        """
        Returns: <side>_<unique_label>
        """
        return f'{self.side}_{self.unique_label}'

    @property
    def naming_convention(self) -> MayaNamingConvention:
        return get_convention(self.naming_convention_name)

    @unlock_model
    def update_model_name(self) -> Optional[Tuple[str, MayaLimbModel]]:
        """
        Compute name based on increment attribute's value and sets self's
        name if any different.
        Returns:
            New name if renamed, else None
        """
        new_name = self.naming_convention.get_name(core_name=self.unique_label,
                item_type=RigDagType.LIMB, side=self.side,
                extra_part='')
        old_name = self.model.nodeName()
        if old_name != new_name:
            result = self.model.rename(new_name)
            return old_name, result
        return None

    def get_single(self, attribute):
        return self.elements.get_single(attribute)

    def get_single_name(self, attribute):
        return self.elements.get_single_name(attribute)

    def connect_single(self, element, attribute):
        self.elements.connect.single(element, attribute)

    @property
    def system_grp(self) -> Transform:
        return self.get_single(LimbAttribute.SYSTEM_GRP)

    @property
    def system_msh_grp(self) -> Transform:
        return self.get_single(LimbAttribute.SYSTEM_MSH_GRP)

    @property
    def system_msh(self) -> Transform:
        return self.get_single(LimbAttribute.SYSTEM_MSH)

    @property
    def msh_grp(self) -> Transform:
        return self.get_single(LimbAttribute.MSH_GRP)

    # @system_grp.setter
    # def system_grp(self, system_grp):
    #     self.connect_single(system_grp, LimbAttribute.SYSTEM_GRP)

    @property
    def leader_model(self) -> MayaLimbModel:
        return self.get_single(LimbAttribute.LEADER)

    #  __          __   ___  __
    # / _` |  | | |  \ |__  /__`
    # \__> \__/ | |__/ |___ .__/
    @property
    def base_guide(self) -> Transform:
        try:
            base_guide = self.get_single(LimbAttribute.BASE_GUIDE)
            if not base_guide:
                raise BaseGuideError(f'Limb {self} does not have any base '
                                     f'guide.')
            return base_guide
        except MissingLimbModelAttributeError as e:
            LOGGER.warning(str(e))
            raise BaseGuideError(str(e))

    @property
    def base_guide_name(self) -> Optional[str]:
        try:
            base_guide = self.get_single_name(LimbAttribute.BASE_GUIDE)
            if not base_guide:
                LOGGER.warning(f'Limb {self} does not have any base guide.')
                return None

            return base_guide
        except MissingLimbModelAttributeError as e:
            LOGGER.warning(str(e))
            raise BaseGuideError(str(e))


    @property
    def up_guide(self) -> Transform:
        return self.get_single(LimbAttribute.UP_GUIDE)

    @up_guide.setter
    def up_guide(self, guide: Transform):
        self.connect_single(guide, LimbAttribute.UP_GUIDE)

    @property
    def up_guide_name(self) -> str:
        return self.get_single_name(LimbAttribute.UP_GUIDE)

    @property
    def tip_guide(self) -> Transform:
        return self.get_single(LimbAttribute.TIP_GUIDE)

    @tip_guide.setter
    def tip_guide(self, guide):
        self.connect_single(guide, LimbAttribute.TIP_GUIDE)

    @property
    def tip_guide_name(self) -> str:
        return self.get_single_name(LimbAttribute.TIP_GUIDE)

    #  __     __
    # |__) | / _`
    # |  \ | \__>
    @property
    def tip_joint(self) -> Joint:
        """Optional joint created based on tip_guide's world matrix."""
        return self.get_single(LimbAttribute.TIP_JOINT)

    @tip_joint.setter
    def tip_joint(self, tip_joint):
        self.connect_single(tip_joint, LimbAttribute.TIP_JOINT)

    @property
    def stretch_skin(self) -> Joint:
        return self.get_single(LimbAttribute.STRETCH_SKIN)

    @property
    def ik_base_anim(self) -> Transform:
        return self.get_single(LimbAttribute.IK_BASE_ANIM)

    @property
    def ik_root_null(self) -> Transform:
        return self.get_single(LimbAttribute.IK_ROOT_NULL)

    @property
    def ik_base_snap(self) -> Transform:
        return self.get_single(LimbAttribute.IK_BASE_SNAP)

    @property
    def fk_pv(self) -> Transform:
        return self.get_single(LimbAttribute.FK_PV)

    @property
    def ik_pv_anim(self) -> Transform:
        return self.get_single(LimbAttribute.IK_PV_ANIM)

    @property
    def ik_tip_anim(self) -> Transform:
        return self.get_single(LimbAttribute.IK_TIP_ANIM)

    @property
    def ik_offset_anim(self) -> Transform:
        return self.get_single(LimbAttribute.IK_OFFSET_ANIM)

    @property
    def children_anim_anchor(self) -> Transform:
        return self.get_single(LimbAttribute.CHILDREN_ANIMS_ANCHOR)

    @property
    def ik_anim_grp(self) -> Transform:
        return self.get_single(LimbAttribute.IK_ANIM_GRP)

    @ik_anim_grp.setter
    def ik_anim_grp(self, ik_anim_grp):
        self.connect_single(ik_anim_grp, LimbAttribute.IK_ANIM_GRP)

    @property
    def ik_handle_null(self) -> Transform:
        return self.get_single(LimbAttribute.IK_HANDLE_NULL)

    @property
    def ik_offset_null(self) -> Transform:
        return self.get_single(LimbAttribute.IK_OFFSET_NULL)

    @property
    def ribbon_geometry(self) -> Transform:
        return self.get_single(LimbAttribute.RIBBON_GEOMETRY)

    @property
    def fingers_anim(self) -> Transform:
        return self.get_single(LimbAttribute.FINGERS_ANIM)

    @property
    def out_offset_null(self) -> Transform:
        return self.get_single(LimbAttribute.OUT_OFFSET_NULL)

    @property
    def in_offset_null(self) -> Transform:
        return self.get_single(LimbAttribute.IN_OFFSET_NULL)

    @property
    def tip_offset_null(self) -> Transform:
        return self.get_single(LimbAttribute.TIP_OFFSET_NULL)

    @property
    def heel_offset_null(self) -> Transform:
        return self.get_single(LimbAttribute.HEEL_OFFSET_NULL)

    @property
    def fk_anim_grp(self) -> Transform:
        return self.get_single(LimbAttribute.FK_ANIM_GRP)

    @property
    def limb_anim_set(self) -> ObjectSet:
        return self.get_single(LimbAttribute.LIMB_ANIM_SET)

    @property
    def all_skin_set(self) -> ObjectSet:
        return self.get_single(LimbAttribute.ALL_SKIN_SET)

    @property
    def aim_anim(self) -> Transform:
        return self.elements.get_single(LimbAttribute.AIM_ANIM)

    @property
    def anim_offset_grp(self) -> Transform:
        return self.get_single(LimbAttribute.ANIM_OFFSET_GRP)

    @property
    def anim_null(self) -> Transform:
        return self.get_single(LimbAttribute.ANIM_NULL)

    @property
    def aim_anim_orig_null(self) -> Transform:
        return self.get_single(LimbAttribute.AIM_ANIM_ORIG_NULL)

    @property
    def fix_skin(self) -> Transform:
        return self.get_single(LimbAttribute.FIX_SKIN)

    @property
    def left_handed_scale_grp(self) -> Transform:
        return self.get_single(LimbAttribute.LEFT_HANDED_SCALE_GRP)
