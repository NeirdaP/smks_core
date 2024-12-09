from abc import abstractmethod

import pymel.core as pm

from smks_core.logging import LOGGER

from smks_core.pymonk.maya.builders.rig_builders._base_rig_builder import (
    _BaseRigBuilder)
from smks_core.pymonk.maya.maya_limbs.maya_eye_limb import MayaEyeLimb


class _BaseEyePartRigBuilder(_BaseRigBuilder):
    def __init__(self, limb: MayaEyeLimb):
        super().__init__(limb)
        self._system_msh = None

    # eye_skin = item_limb_property(LimbAttribute.EYE_SKIN, None)
    # aim_anim = item_limb_property(LimbAttribute.AIM_ANIM, None)
    #
    # anim_offset_grp = item_limb_property(LimbAttribute.ANIM_OFFSET_GRP, None)

    @property
    def name(self):
        return self.__class__.__name__.lower()

    @property
    def limb(self) -> MayaEyeLimb:
        return self._limb

    @property
    def system_msh(self):
        return self._system_msh

    @system_msh.setter
    def system_msh(self, system_msh):
        self._system_msh = system_msh

    def _bind_skin(self):
        pm.skinCluster(self.limb.eye_skin, self.system_msh,
                       maximumInfluences=1, obeyMaxInfluences=True)

    @property
    def eyeball_aperture_system_grp_attr(self):
        return self.system_grp.eyeball_aperture

    @abstractmethod
    def _create_part_anim(self):
        self.anim, self.anim_node = pm.circle(
            normal=self.limb.aim_vector,
            n=self.limb.naming.get_name('controller', self.name))
        pm.parent(self.anim, self.limb.aim_anim, relative=True)
        pm.connectAttr(self.eyeball_aperture_system_grp_attr,
                       self.anim_node.radius)
        # self.anim.overrideEnabled.set(True)
        # self.anim.overrideDisplayType.set(1)

    def _create_ffd_system(self):
        self.ffd_system_grp = self._create_group('ffd_system')
        self.ffd_null = self._create_null('ffd')
        pm.select(clear=True)
        name = self.limb.naming_convention.get_name(self.limb.unique_label,
                                               'lattice',
                                                    side=self.limb.side)
        lattice_nodes = pm.lattice(divisions=(3, ) * 3, ldivisions=(3, ) * 3,
                                   name=name)
        LOGGER.debug(f'lattice_nodes: {lattice_nodes}')
        ffd = lattice_nodes[0]
        LOGGER.debug(f'ffd: {ffd}')
        ffd.outsideLattice.set(1)  # set to all

        self.ffd = lattice_nodes[0]
        LOGGER.debug('self.ffd: {}'.format(self.ffd))
        self.lattice = lattice_nodes[1]
        self.lattice_base = lattice_nodes[2]
        LOGGER.debug(f'self.lattice: {self.lattice}')
        LOGGER.debug(f'self.lattice_base: {self.lattice_base}')
        pm.parent(self.lattice, self.ffd_null)
        pm.parent(self.lattice_base, self.ffd_null)
        pm.parent(self.ffd_null, self.ffd_system_grp)
        pm.parent(self.ffd_system_grp, self.system_grp)

        pm.xform(self.ffd_null, matrix=pm.xform(
            self.guide_joint, q=True, ws=True, matrix=True))
        self.ffd_null.s.set((self.limb.radius * 2, ) * 3)

        self._add_geometries_to_skin_set((self.lattice, ))

    def add_ffd(self):
        self._create_ffd_system()

    def build(self):
        self._bind_skin()
        self._create_part_anim()
