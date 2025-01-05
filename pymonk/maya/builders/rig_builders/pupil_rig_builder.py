import pymel.core as pm

from smks_core.maya.nodes.attributes.add import add_attr
from smks_core.maya.nodes.attributes.enums import MayaAttributeType
from smks_core.pymonk.maya.builders.eye.eye_part_mixin import PupilMixin
from smks_core.pymonk.maya.builders.rig_builders._eye_part_rig_builder import (
    _EyePartRigBuilder)


class PupilRigBuilder(PupilMixin, _EyePartRigBuilder):
    def _create_part_anim(self):
        name = self.get_name('controller', self.name)
        matrix = pm.xform(self.aim_anim, q=True, ws=True, m=True)
        self.anim, self.anim_node = pm.circle(normal=self.aim_vector, n=name)

        self.anim, self.anim_node = self._create_circle_anim(self.name,
                parent=self.aim_anim, shape_direction=self.aim_vector,
                parent_controller=self.aim_anim, matrix=matrix)

        pm.parent(self.anim, self.limb.aim_anim, relative=True)
        pm.connectAttr(self.limb_system_grp.real_pupil_radius,
                       self.anim_node.radius)
        self.anim.t.set(lock=True)
        self.anim.r.set(lock=True)
        self.anim.sy.set(lock=True)

        settings = (
        ('width', self.anim.scaleX, self.anim_offset_grp.pupil_width),
        ('height', self.anim.scaleZ, self.anim_offset_grp.pupil_height))
        for label, anim_attr, offset_grp_attr in settings:
            # ratio_mdl = self._create_node('multDoubleLinear',
            #                               f'pupil_{label}_ratio')
            # pm.connectAttr(anim_attr, ratio_mdl.input1)
            # ratio_mdl.input2.set(10)
            # pm.connectAttr(ratio_mdl.output, offset_grp_attr)
            pm.connectAttr(anim_attr, offset_grp_attr)

        pm.transformLimits(self.anim, enableScaleX=(True, True), sx=(0, 1),
                           enableScaleZ=(True, True), sz=(0, 1))

        pupil_radius_attr = add_attr(self.anim, MayaAttributeType.DOUBLE,
                                     'radius')
        pupil_depth_attr = add_attr(self.anim, MayaAttributeType.DOUBLE,
                                    'depth')
        pm.connectAttr(pupil_radius_attr, self.anim_offset_grp.pupil_radius)
        pm.connectAttr(pupil_depth_attr, self.anim_offset_grp.pupil_depth)
