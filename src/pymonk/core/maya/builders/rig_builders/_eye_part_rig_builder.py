import pymel.core as pm

from smks_core.src.maya.nodes.attributes.get.cmds import (
    get_transform_rotate_order)
from smks_core.src.maya.nodes.xforms.cmds import get_world_matrix
from smks_core.src.pymonk.core.exceptions.builders import MissingSystemMshError
from smks_core.src.pymonk.core.maya.builders.rig_builders.eye_rig_builder\
    import EyeRigBuilder
from smks_core.src.pymonk.core.maya.limbs.attributes.limb_attributes import (
    LimbAttribute)

from smks_core.src.pymonk.core.maya.maya_limbs.maya_eye_limb import MayaEyeLimb


class _EyePartRigBuilder(EyeRigBuilder):
    # region Properties
    @property
    def name(self):
        # return self.__class__.__name__.lower()
        return self.eye_part

    @property
    def eye_skin(self):
        return self.limb.eye_system_skin

    @property
    def limb(self) -> MayaEyeLimb:
        return self._limb

    @property
    def eyeball_aperture_system_grp_attr(self):
        return self.limb_system_grp.eyeball_aperture
    # endregion

    # region Public Methods
    def build(self):
        if not self.system_msh:
            raise MissingSystemMshError('Please build Mod first.')
        self._bind_skin()
        self._create_part_anim()
        self._create_or_update_limb_anim_set((LimbAttribute.IK_ANIMS, ))
    # endregion

    # region Private Methods
    def _create_part_anim(self):
        # name = self.get_name(MayaNodeType.CONTROLLER, self.name)
        # self.anim, self.anim_node = pm.circle(normal=self.limb.aim_vector,
        #                                       n=name)
        # pm.parent(self.anim, self.limb.aim_anim, relative=True)

        self.anim, self.anim_node = self._create_circle_anim(
                extra_part='',
                color=self.ik_color,
                parent=self.aim_anim,
                shape_direction=self.aim_vector,
                parent_controller=self.aim_anim,
                matrix=get_world_matrix(self.aim_anim_name),
                rotate_order=get_transform_rotate_order(self.aim_anim_name),
                pymonk_type=LimbAttribute.IK_ANIMS)

        pm.connectAttr(self.eyeball_aperture_system_grp_attr,
                       self.anim_node.radius)
        # self.anim.overrideEnabled.set(True)
        # self.anim.overrideDisplayType.set(1)

    def _bind_skin(self):
        pm.skinCluster(self.eye_skin, self.system_msh,
                       maximumInfluences=1, obeyMaxInfluences=True)
    # endregion
