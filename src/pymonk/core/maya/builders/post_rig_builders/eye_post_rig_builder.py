import pymel.core as pm
from maya import cmds

from smks_core.src.logging.singletons import LOGGER
from smks_core.src.maya.nodes.dg.enums import MayaDgType
from smks_core.src.pymonk.core.enums.pymonk_enum import PymonkEnum
from smks_core.src.pymonk.core.maya.builders.rig_builders.eye_fk_rig_builder\
    import EyeFkRigBuilder
from smks_core.src.pymonk.core.maya.limb_type_tools import (
    get_maya_limb_of_build_type)


class EyePostRigBuilder(EyeFkRigBuilder):

    # region Properties
    @property
    def meshes(self):
        return [self.limb.cornea_msh,
                self.limb.eyeball_msh,
                self.limb.iris_msh,
                self.limb.pupil_msh,
                self.limb.specular_msh]
    # endregion

    # region Public Methods
    def build(self):
        self._create_ffd_system()
    # endregion

    # region Private Methods
    def _add_msh_to_ffd(self, ffd):
        LOGGER.info(f'ffd: {ffd}')
        LOGGER.info(f'self.limb_msh_grp: {self.limb_msh_grp}')
        cmds.deformer(str(ffd), e=True, g=str(self.limb_msh_grp))

    @staticmethod
    def _get_parent_joints():
        """
        Assuming that There is a Squint limb and is a parent of the eye.
        TODO - Make it bullet proof - Avoid returning eyes limb joints.
        Returns:
            List of joints from parent/squint
        """
        # Getting squint in case parent is eyes
        squint = get_maya_limb_of_build_type(PymonkEnum.SQUINT)
        return squint.skin_joints  # get joints from squint

    def _skin_lattice(self, lattice):
        """Skin given lattice with parent's skin joints"""

        # joints = self._get_parent_joints()
        joints = self.limb.skin_joints[:1]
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
    # endregion
