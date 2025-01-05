import pymel.core as pm
from pymel.core import Attribute
from pymel.core.nodetypes import Transform

from smks_core.logging import LOGGER
from smks_core.maya.display import set_anim_color
from smks_core.maya.nodes.attributes.add import add_attr
from smks_core.maya.nodes.attributes.enums import MayaAttributeType
from smks_core.maya.nodes.enums import MayaNodeType
from smks_core.pymonk.maya.builders.eye.eye_part_mixin import SpecularMixin
from smks_core.pymonk.maya.builders.rig_builders._eye_part_rig_builder\
    import _EyePartRigBuilder


class SpecularRigBuilder(SpecularMixin, _EyePartRigBuilder):
    
    def __init__(self, limb):
        super().__init__(limb)
        self._offset_anim_null = None
        self._anim = None
        self._anim_node = None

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

        specular_offset_set_range = self._create_node(MayaNodeType.SET_RANGE,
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

    def build(self):
        aim_anim = self.limb.aim_anim
        anim_offset_grp = self.limb.anim_offset_grp

        matrix = pm.xform(aim_anim, q=True, ws=True, matrix=True)
        self.offset_anim_null = self._create_null('specular_offset_anim',
                                                  parent=aim_anim,
                                                  matrix=matrix)

        # self.anim, self.anim_node = pm.circle(
        #     normal=self.aim_vector,
        #         n=self.get_name('controller', self.name))
        LOGGER.info(f'self.aim_vector: {self.aim_vector}')
        name = self.get_name('controller', self.name)
        self.anim, self.anim_node = self._create_circle_anim(
                name, parent=self.offset_anim_null,
                shape_direction=self.aim_vector,
                parent_controller=aim_anim, matrix=matrix)
        set_anim_color(self.anim, self.ik_color)
        pm.connectAttr(self.limb_system_grp.real_specular_radius,
                       self.anim_node.radius)

        # raise RuntimeError('TMP')  # Still Ok

        self._connect_specular_offset_null()
        self.anim.r.set(lock=True)

        # raise RuntimeError('TMP') -- Not Ok

        negated_translate_z = self._get_negated_attr(self.anim.translateZ)

        specular_anim_offset_set_range = self._create_node(
                MayaNodeType.SET_RANGE,'specular_anim_offset')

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

        specular_radius_attr = add_attr(self.anim, MayaAttributeType.DOUBLE,
                                        'radius')
        pm.connectAttr(specular_radius_attr, anim_offset_grp.specular_radius)
        specular_depth_attr = add_attr(self.anim, MayaAttributeType.DOUBLE,
                                       'depth')
        pm.connectAttr(specular_depth_attr,
                       anim_offset_grp.specular_depth_ratio)
        specular_display_attr = add_attr(self.anim, MayaAttributeType.BOOL,
                                         'display', dv=True)
        pm.connectAttr(specular_display_attr, self.msh.v)
