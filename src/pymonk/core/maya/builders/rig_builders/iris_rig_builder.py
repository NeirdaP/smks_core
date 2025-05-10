import pymel.core as pm

from smks_core.src.maya.nodes.attributes.add import add_attr
from smks_core.src.maya.nodes.attributes.enums import MayaAttributeType
from smks_core.src.maya.nodes.attributes.get.cmds import \
    get_transform_rotate_order
from smks_core.src.maya.nodes.xforms.cmds import get_world_matrix
from smks_core.src.pymonk.core.maya.builders.eye.eye_part_mixin import IrisMixin
from smks_core.src.pymonk.core.maya.builders.rig_builders._eye_part_rig_builder import _EyePartRigBuilder
from smks_core.src.pymonk.core.maya.limbs.attributes.limb_attributes import \
    LimbAttribute


class IrisRigBuilder(IrisMixin, _EyePartRigBuilder):
    def _create_part_anim(self):
        anim_offset_grp = self.limb.anim_offset_grp
        # self.anim, self.anim_node = pm.circle(normal=self.aim_vector,
        #                                       n=self.get_name('controller',
        #                                                        self.name))
        # pm.parent(self.anim, self.limb.aim_anim, relative=True)
        self.anim, self.anim_node = self._create_circle_anim(
                extra_part='',
                color=self.ik_color, parent=self.aim_anim,
                shape_direction=self.aim_vector,
                parent_controller=self.aim_anim,
                matrix=get_world_matrix(self.aim_anim_name),
                rotate_order=get_transform_rotate_order(self.aim_anim_name),
                pymonk_type=LimbAttribute.IK_ANIMS)
        pm.connectAttr(self.limb_system_grp.eyeball_aperture,
                       self.anim_node.radius)
        self.anim.t.set(lock=True)
        self.anim.r.set(lock=True)
        self.anim.sy.set(lock=True)

        settings = (('width', self.anim.scaleX, anim_offset_grp.iris_width),
                    ('height', self.anim.scaleZ, anim_offset_grp.iris_height))
        for label, anim_attr, offset_grp_attr in settings:
            pm.connectAttr(anim_attr, offset_grp_attr)

        pm.transformLimits(self.anim, enableScaleX=(True, True), sx=(0, 1),
                           enableScaleZ=(True, True), sz=(0, 1))

        double = MayaAttributeType.DOUBLE
        iris_radius_attr = add_attr(self.anim, double, 'radius')
        iris_radius_offset_attr = add_attr(self.anim, double, 'radius_offset')
        iris_inner_depth_attr = add_attr(self.anim, double, 'inner_depth')
        iris_outer_depth_attr = add_attr(self.anim, double, 'outer_depth')
        iris_fade_attr = add_attr(self.anim, double, 'fade')

        pm.connectAttr(iris_radius_attr, anim_offset_grp.iris_radius)
        pm.connectAttr(iris_radius_offset_attr,
                       anim_offset_grp.iris_radius_offset)
        pm.connectAttr(iris_inner_depth_attr, anim_offset_grp.iris_inner_depth)
        pm.connectAttr(iris_outer_depth_attr, anim_offset_grp.iris_outer_depth)
        pm.connectAttr(iris_fade_attr, anim_offset_grp.iris_fade)
