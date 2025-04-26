import pymel.core as pm
from maya import cmds

from smks_core.src.logging import LOGGER
from smks_core.src.maya.nodes.dg.enums import MayaDgType
from smks_core.src.pymonk.core.maya.builders.rig_builders.eye_rig_builder import (
    EyeRigBuilder)


class EyePostRigBuilder(EyeRigBuilder):

    @property
    def meshes(self):
        return [self.limb.cornea_msh,
                self.limb.eyeball_msh,
                self.limb.iris_msh,
                self.limb.pupil_msh,
                self.limb.specular_msh]

    def _add_msh_to_ffd(self, ffd):
        LOGGER.info(f'ffd: {ffd}')
        LOGGER.info(f'self.limb_msh_grp: {self.limb_msh_grp}')
        cmds.deformer(str(ffd), e=True, g=str(self.limb_msh_grp))

    def _skin_lattice(self, lattice):
        """Skin given lattice with parent's skin joints"""
        joints = self.grand_parent.skin_joints  # skip eyes, get from squint
        name = self.get_name(MayaDgType.SKIN_CLUSTER,
                             core_name=self.limb.build_type,
                             side=self.side)
        skin_cluster = pm.skinCluster(lattice, joints,
                                      tsb=True,
                                      bindMethod=0,
                                      maximumInfluences=1,
                                      obeyMaxInfluences=True,
                                      n=name)

    def _create_ffd_system(self):
        LOGGER.info(f'Adding ffd on limb: {self.limb}')

        ffd_system_grp = self._create_group('ffd_system',
                                            parent=self.limb_system_grp)
        ffd_null = self._create_null('ffd', parent=ffd_system_grp)
        pm.select(clear=True)
        lattice_nodes = pm.lattice(divisions=(3, ) * 3, ldivisions=(3, ) * 3,
                                   name=self.get_name(MayaDgType.LATTICE))
        LOGGER.info(f'lattice_nodes: {lattice_nodes}')
        ffd = lattice_nodes[0]
        LOGGER.info(f'ffd: {ffd}')
        ffd.outsideLattice.set(1)  # set to all

        ffd = lattice_nodes[0]
        LOGGER.info(f'self.ffd: {ffd}')
        lattice = lattice_nodes[1]
        lattice_base = lattice_nodes[2]

        LOGGER.info(f'lattice: {lattice}')
        LOGGER.info(f'lattice_base: {lattice_base}')

        pm.parent(lattice, ffd_null)
        pm.parent(lattice_base, ffd_null)

        pm.xform(ffd_null, matrix=pm.xform(self.guide_joint, q=True, ws=True,
                                           matrix=True))
        ffd_null.s.set((self.limb.radius * 2, ) * 3)
        self._create_or_update_limb_anim_set()
        self._add_msh_to_ffd(ffd)
        self._skin_lattice(lattice)
        self._add_geometries_to_skin_set((lattice, ))

    def build(self):
        self._create_ffd_system()
