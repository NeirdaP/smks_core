import pymel.core as pm

from smks_core.maya.nodes.attributes.add import add_attr
from smks_core.maya.nodes.attributes.enums import MayaAttributeType
from smks_core.maya.nodes.enums import MayaNodeType
from smks_core.maya.nodes.xforms.cmds import get_world_matrix
from smks_core.pymonk.maya.builders.eye.eye_part_mixin import EyeballMixin
from smks_core.pymonk.maya.builders.rig_builders._eye_part_rig_builder import (
    _EyePartRigBuilder)


class EyeballRigBuilder(EyeballMixin, _EyePartRigBuilder):
    def _create_part_anim(self):
        # name = self.get_name(MayaNodeType.CONTROLLER, self.name)
        # self.anim, self.anim_node = pm.circle(normal=self.aim_vector, n=name)
        # pm.parent(self.anim, self.limb.aim_anim, relative=True)

        self.anim, self.anim_node = self._create_circle_anim(
                extra_part='',
                color=self.ik_color,
                parent=self.aim_anim,
                shape_direction=self.aim_vector,
                parent_controller=self.aim_anim,
                matrix=get_world_matrix(f'{self.aim_anim}'))

        pm.connectAttr(self.limb_system_grp.real_eyeball_radius,
                       self.anim_node.radius)
        self.anim.t.set(lock=True)
        self.anim.r.set(lock=True)

        eyeball_ratio_offset_attr = add_attr(self.anim,
                                             MayaAttributeType.DOUBLE,
                                             'radius')
        pm.connectAttr(eyeball_ratio_offset_attr,
                       self.limb.anim_offset_grp.eyeball_ratio)
