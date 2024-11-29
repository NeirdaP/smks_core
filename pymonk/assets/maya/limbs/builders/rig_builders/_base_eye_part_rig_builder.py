from abc import abstractmethod

import pymel.core as pm

from smks_core.logging import LOGGER

from smks_core.pymonk.assets.maya.limbs.builders.rig_builders._base_rig_builder import (
    _BaseRigBuilder)
from smks_core.pymonk.assets.maya.limbs.models.limb_model_properties import \
    item_limb_property

from smks_core.pymonk.assets.maya.limbs.models.attribute_registry import (
    AttributeRegistry as Ae)


class _BaseEyePartRigBuilder(_BaseRigBuilder):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._system_msh = None

    eye_skin = item_limb_property(Ae.EYE_SKIN, None)
    aim_anim = item_limb_property(Ae.AIM_ANIM, None)

    anim_offset_grp = item_limb_property(Ae.ANIM_OFFSET_GRP, None)

    @property
    def name(self):
        return self.__class__.__name__.lower()

    @property
    def system_msh(self):
        return self._system_msh

    @system_msh.setter
    def system_msh(self, system_msh):
        self._system_msh = system_msh

    def _bind_skin(self):
        pm.skinCluster(self.eye_skin, self.system_msh,
                       maximumInfluences=1, obeyMaxInfluences=True)

    @property
    def eyeball_aperture_system_grp_attr(self):
        return self.system_grp.eyeball_aperture

    @abstractmethod
    def _create_part_anim(self):
        self.anim, self.anim_node = pm.circle(
            normal=self.aim_vector,
            n=self._get_name('controller', self.name))
        pm.parent(self.anim, self.aim_anim, relative=True)
        pm.connectAttr(self.eyeball_aperture_system_grp_attr,
                       self.anim_node.radius)
        # self.anim.overrideEnabled.set(True)
        # self.anim.overrideDisplayType.set(1)

    def _create_ffd_system(self):
        self.ffd_system_grp = self._create_group('ffd_system')
        self.ffd_null = self._create_null('ffd')
        pm.select(clear=True)
        name = self.naming_convention.get_name(self.unique_label, 'lattice',
                                               side=self.side)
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
        self.ffd_null.s.set((self.radius * 2, ) * 3)

        self._add_geometries_to_skin_set((self.lattice, ))

    def add_ffd(self):
        self._create_ffd_system()

    def build(self):
        self._bind_skin()
        self._create_part_anim()
