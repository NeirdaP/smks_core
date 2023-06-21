import pymel.core as pm

from smks_core.logging import LOGGER, SPACE, Indent
from smks_core.rigging.pymonk.maya_limb.builders.rig_builders.base_ribbon_rig_builder import \
    BaseRibbonRigBuilder
from smks_core.rigging.pymonk.maya_limb.builders.rig_builders.skin_proxy_builder import \
    SkinProxyBuilder

from smks_core.utils.python.math_tools import perpendicular_vector

from smks_core.rigging.script_curve import get_curve_dict_from_transforms
from smks_core.rigging.skinning import copy_skin
from smks_core.rigging.blendshape_tools import add_input_blendshape

from smks_core.utils.python.math_tools import similar_float_lists, \
    compare_list_values
from smks_core.utils.maya import axes
from smks_core.utils.maya.attributes import add_attr
from smks_core.utils.maya.display import set_color

from smks_core.rigging import mass_conservation
from smks_core.rigging.shapes_lib import ShapePresets
from smks_core.rigging.xforms import position_to_matrix

from smks_core.rigging.pymonk.pymonk_enum import PymonkEnum
from smks_core.rigging.pymonk.maya_limb.pymel_limb_exceptions import \
    ExistingTipJointError, TipGuideError
from smks_core.rigging.pymonk.maya_limb.pymel_limb_properties import \
    item_limb_property
from smks_core.rigging.pymonk.maya_limb.pymel_limb_attributes import \
    AttributesEnum

SYSTEM_NODES = AttributesEnum.SYSTEM_NODES


class RibbonRigBuilder(BaseRibbonRigBuilder):
    """
    Ribbon Rig builder that creates Ribbon from skin_joints.
    """

    def __init__(self, *args, **kwargs):
        super(RibbonRigBuilder, self).__init__(*args, **kwargs)

    def build(self):
        """
        Create an n subdivisions nurbs plane with sticky joints on it.
        """
        self._pre_build()

        try:
            self._create_tip_joint()
        except (ExistingTipJointError, TipGuideError) as e:
            LOGGER.warning(str(e))

        self._initialize_parameters()

        self._create_system_grp()
        self._create_nurbs_surface_geometry()
        self._create_follicles()
        self._create_joints()

        self._create_skin_proxy_curve()

        if self.use_history:
            self._skin_length_build_curves()
            self._rebuild_straight_curves()
            self._blendshape_curves()
        else:
            self.skin_geometry()

        self._create_anims()

        self._add_mass_compensation()
        self._add_skin_proxy()
        pm.select(self.system_grp, replace=True)
        self._attach_ribbon()

        self._create_or_update_limb_anim_set(
            anim_type_attributes=(AttributesEnum.RIBBON_LEADER_ANIMS,
                                  AttributesEnum.RIBBON_FOLLOWER_ANIMS))
        self._post_build()

    def delete(self):
        pass
