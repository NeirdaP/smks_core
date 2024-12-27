import pymel.core as pm
from pymel.core import Attribute

from smks_core.maya.nodes.attributes.add import add_attr
from smks_core.maya.nodes.attributes.enums import MayaAttributeType
from smks_core.pymonk.maya.builders.eye.eye_part_mixin import SpecularMixin
from smks_core.pymonk.maya.builders.rig_builders._eye_part_rig_builder\
    import _EyePartRigBuilder


class SpecularRigBuilder(SpecularMixin, _EyePartRigBuilder):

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
        anim_null = self.anim_null

        # get negated radius value
        negated_radius = self._get_negated_attr(self.eye_radius_attr)

        specular_offset_set_range = self._create_node('setRange',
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

        pm.connectAttr(model.eye_radius, specular_offset_set_range.maxX)
        pm.connectAttr(model.eye_radius, specular_offset_set_range.maxZ)

        pm.connectAttr(specular_offset_set_range.outValueX, anim_null.tx)
        negated_out_value_z = self._get_negated_attr(
            specular_offset_set_range.outValueZ)
        pm.connectAttr(negated_out_value_z, anim_null.tz)

    def build(self):
        aim_anim = self.limb.aim_anim
        anim_offset_grp = self.limb.anim_offset_grp

        matrix = pm.xform(aim_anim, q=True, ws=True, matrix=True)
        anim_null = self._create_null('specular_offset_anim', parent=aim_anim,
                                      matrix=matrix)
        # self.anim, self.anim_node = pm.circle(
        #     normal=self.aim_vector,
        #         n=self.get_name('controller', self.name))
        anim, anim_node = self._create_circle_anim(self.name,
                shape_direction=self.aim_vector, parent=anim_null,
                parent_controller=aim_anim, matrix=matrix)
        pm.connectAttr(self.limb_system_grp.real_specular_radius,
                       anim_node.radius)
        self._connect_specular_offset_null()
        anim.r.set(lock=True)

        negated_translate_z = self._get_negated_attr(anim.translateZ)

        specular_anim_offset_set_range = self._create_node('setRange',
                'specular_anim_offset')

        # Specular Horizontal Offset (X Channel)
        pm.connectAttr(anim.translateX,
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

        specular_radius_attr = add_attr(anim, MayaAttributeType.DOUBLE,
                                        'radius')
        pm.connectAttr(specular_radius_attr, anim_offset_grp.specular_radius)
        specular_depth_attr = add_attr(anim, MayaAttributeType.DOUBLE,'depth')
        pm.connectAttr(specular_depth_attr,
                       anim_offset_grp.specular_depth_ratio)
        specular_display_attr = add_attr(anim, MayaAttributeType.BOOL,
                                         'display', dv=True)
        pm.connectAttr(specular_display_attr, self.msh.v)
