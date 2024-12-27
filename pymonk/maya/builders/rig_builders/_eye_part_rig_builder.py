import pymel.core as pm

from smks_core.logging import LOGGER
from smks_core.maya.nodes.enums import MayaNodeType
from smks_core.pymonk.exceptions.builders import MissingSystemMshError
from smks_core.pymonk.maya.builders.rig_builders.eye_rig_builder import (
    EyeRigBuilder)

from smks_core.pymonk.maya.maya_limbs.maya_eye_limb import MayaEyeLimb


class _EyePartRigBuilder(EyeRigBuilder):

    @property
    def name(self):
        return self.__class__.__name__.lower()

    @property
    def eye_skin(self):
        return self.limb.eye_skin

    @property
    def limb(self) -> MayaEyeLimb:
        return self._limb

    def _bind_skin(self):
        LOGGER.info(f'self.eye_skin: {self.eye_skin}')
        LOGGER.info(f'self.system_msh: {self.system_msh}')
        pm.skinCluster(self.eye_skin, self.system_msh,
                       maximumInfluences=1, obeyMaxInfluences=True)

    @property
    def eyeball_aperture_system_grp_attr(self):
        return self.limb_system_grp.eyeball_aperture

    def _create_part_anim(self):
        name = self.get_name(MayaNodeType.CONTROLLER, self.name)
        self.anim, self.anim_node = pm.circle(normal=self.limb.aim_vector,
                                              n=name)
        pm.parent(self.anim, self.limb.aim_anim, relative=True)
        pm.connectAttr(self.eyeball_aperture_system_grp_attr,
                       self.anim_node.radius)
        # self.anim.overrideEnabled.set(True)
        # self.anim.overrideDisplayType.set(1)

    def build(self):
        if not self.system_msh:
            raise MissingSystemMshError('Please build Mod first.')
        self._bind_skin()
        self._create_part_anim()
