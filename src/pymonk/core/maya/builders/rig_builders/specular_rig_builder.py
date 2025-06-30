import pymel.core as pm
from pymel.core import Attribute
from pymel.core.nodetypes import Transform

from smks_core.src.maya.nodes.attributes.add import add_attr
from smks_core.src.maya.nodes.attributes.attribute_types import DoubleAttr
from smks_core.src.maya.nodes.attributes.enums import MayaAttributeType
from smks_core.src.maya.nodes.attributes.get.cmds import (
    get_transform_rotate_order)
from smks_core.src.maya.nodes.dg.enums import MayaDgType
from smks_core.src.maya.nodes.xforms.cmds import get_world_matrix
from smks_core.src.pymonk.core.maya.builders.decorators import log_build
from smks_core.src.pymonk.core.maya.builders.eye.eye_part_mixin import (
    SpecularMixin)
from smks_core.src.pymonk.core.maya.builders.rig_builders.\
    _eye_part_rig_builder import _EyePartRigBuilder
from smks_core.src.pymonk.core.maya.limbs.attributes.limb_attributes import (
    LimbAttribute)


class SpecularRigBuilder(SpecularMixin, _EyePartRigBuilder):
    
    def __init__(self, limb):
        super().__init__(limb)
        self._offset_anim_null = None
        self._anim = None
        self._anim_node = None

    # region Properties
    @property
    def offset_anim_null(self) -> Transform:
        return self._offset_anim_null

    @offset_anim_null.setter
    def offset_anim_null(self, offset_anim_null: Transform):
        self._offset_anim_null = offset_anim_null

    @property
    def anim(self) -> Transform:
        return self._anim

    @anim.setter
    def anim(self, anim: Transform):
        self._anim = anim

    @property
    def anim_node(self) -> Transform:
        return self._anim_node

    @anim_node.setter
    def anim_node(self, anim_node: Transform):
        self._anim_node = anim_node

    @property
    def eye_radius_attr(self) -> Attribute:
        return self.limb.eye_radius_attr
    # endregion

    # region Public Methods
    @log_build
    def build(self):
        aim_anim = self.limb.aim_anim
        anim_offset_grp = self.limb.anim_offset_grp
        aim_anim_name = self.aim_anim_name
        matrix = get_world_matrix(aim_anim_name)
        rotate_order = get_transform_rotate_order(aim_anim_name)
        self.offset_anim_null = self._create_null(
                f'{self.eye_part}_offset_anim',
                parent=aim_anim,
                matrix=matrix,
                rotate_order=rotate_order)
        self.anim, self.anim_node = self._create_circle_anim(
                extra_part='',
                color=self.ik_color,
                parent=self.offset_anim_null,
                shape_direction=self.aim_vector,
                parent_controller=aim_anim,
                matrix=matrix,
                rotate_order=rotate_order,
                pymonk_type=LimbAttribute.IK_ANIMS)
        self.real_specular_radius_attr.connect(self.anim_node.radius)

        # raise RuntimeError('TMP')  # Still Ok

        self._connect_specular_offset_null()
        self.anim.r.set(lock=True)

        # raise RuntimeError('TMP') -- Not Ok

        negated_translate_z = self._get_negated_attr(self.anim.translateZ)

        specular_anim_offset_set_range = self._create_node(
                MayaDgType.SET_RANGE, 'specular_anim_offset')

        # Specular Horizontal Offset (X Channel)
        pm.connectAttr(self.anim.translateX,
                       specular_anim_offset_set_range.valueX)
        pm.connectAttr(negated_translate_z,
                       specular_anim_offset_set_range.valueZ)

        min_value = -10
        max_value = 10

        negated_eye_radius_attr = self._get_negated_attr(
                self.limb.eye_radius_attr)
        pm.connectAttr(negated_eye_radius_attr,
                       specular_anim_offset_set_range.oldMinX)
        pm.connectAttr(negated_eye_radius_attr,
                       specular_anim_offset_set_range.oldMinZ)
        pm.connectAttr(self.limb_system_grp.eye_radius,
                       specular_anim_offset_set_range.oldMaxX)
        pm.connectAttr(self.limb_system_grp.eye_radius,
                       specular_anim_offset_set_range.oldMaxZ)

        specular_anim_offset_set_range.minX.set(min_value)
        specular_anim_offset_set_range.maxX.set(max_value)
        specular_anim_offset_set_range.minZ.set(min_value)
        specular_anim_offset_set_range.maxZ.set(max_value)

        pm.connectAttr(specular_anim_offset_set_range.outValueX,
                       anim_offset_grp.specular_horizontal_offset)
        pm.connectAttr(specular_anim_offset_set_range.outValueZ,
                       anim_offset_grp.specular_vertical_offset)
        # ---

        specular_radius_attr = add_attr(self.anim,
                                        MayaAttributeType.DOUBLE, 'radius')
        pm.connectAttr(specular_radius_attr,
                       anim_offset_grp.specular_radius)
        specular_depth_attr = add_attr(self.anim, MayaAttributeType.DOUBLE,
                                       'depth')
        pm.connectAttr(specular_depth_attr,
                       anim_offset_grp.specular_depth_ratio)
        specular_display_attr = add_attr(self.anim, MayaAttributeType.BOOL,
                                         'display', dv=True)
        pm.connectAttr(specular_display_attr, self.msh.v)  # endregion

        self._create_or_update_limb_anim_set((LimbAttribute.IK_ANIMS, ))

    # region Private Methods
    def _connect_specular_offset_null(self):
        """
        Connect the PymelLimb's specular offset attributes into the anim_null's
        translation to mimic the default placement of the actual specular on
        the controller's default position.
        """
        model = self.limb.model
        # anim_null = self.anim_null

        # get negated radius value
        negated_radius = self._get_negated_attr(self.eye_radius_attr)

        specular_offset_set_range = self._create_node(MayaDgType.SET_RANGE,
                                                      'specular_offset')

        # Specular Horizontal Offset (X Channel)
        pm.connectAttr(model.specular_horizontal_offset,
                       specular_offset_set_range.valueX)
        pm.connectAttr(model.specular_vertical_offset,
                       specular_offset_set_range.valueZ)

        old_min = -10
        old_max = 10

        specular_offset_set_range.oldMinX.set(old_min)
        specular_offset_set_range.oldMaxX.set(old_max)
        specular_offset_set_range.oldMinZ.set(old_min)
        specular_offset_set_range.oldMaxZ.set(old_max)

        pm.connectAttr(negated_radius, specular_offset_set_range.minX)
        pm.connectAttr(negated_radius, specular_offset_set_range.minZ)

        # raise RuntimeError('TMP')  # Still Ok

        pm.connectAttr(model.eye_radius, specular_offset_set_range.maxX)
        pm.connectAttr(model.eye_radius, specular_offset_set_range.maxZ)

        pm.connectAttr(specular_offset_set_range.outValueX,
                       self.offset_anim_null.tx)
        # raise RuntimeError('TMP')  # Not Ok
        negated_out_value_z = self._get_negated_attr(
            specular_offset_set_range.outValueZ)
        pm.connectAttr(negated_out_value_z, self.offset_anim_null.tz)
    # endregion
