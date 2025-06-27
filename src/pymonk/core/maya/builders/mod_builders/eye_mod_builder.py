import pymel.core as pm

from smks_core.src.maya.nodes.constraints.tools.pymel import matrix_constraint

from smks_core.src.logging.utils import get_
from smks_core.src.logging.singletons import LOGGER
from smks_core.src.maya.nodes.dg.enums import MayaDgType

from smks_core.src.pymonk.core.exceptions.builders import ExistingModError
from smks_core.src.pymonk.core.maya.builders.mod_builders.mod_builder import (
    ModMayaBuilder)
from smks_core.src.pymonk.core.maya.limbs.attributes.eye_limb_attributes import EyeLimbAttribute
from smks_core.src.pymonk.core.maya.limbs.attributes.limb_attributes import LimbAttribute
from smks_core.src.pymonk.core.maya.maya_limbs.maya_eye_limb import MayaEyeLimb


class EyeModBuilder(ModMayaBuilder):

    def __init__(self, limb):
        super().__init__(limb)
        self.allowed_elements = {
            LimbAttribute.SYSTEM_NODES,

            LimbAttribute.SYSTEM_GRP,
            EyeLimbAttribute.BUILD_GRP,
            EyeLimbAttribute.BUILD_CRV_GRP,
            EyeLimbAttribute.BUILD_SURF_GRP,
            EyeLimbAttribute.REVOLVE_BUILD_CRV_GRP,
            EyeLimbAttribute.LOFT_BUILD_CRV_GRP,
            EyeLimbAttribute.REVOLVE_SURF_GRP,
            EyeLimbAttribute.LOFTED_SURF_GRP,
            LimbAttribute.SYSTEM_MSH_GRP,
            LimbAttribute.MSH_GRP,
            LimbAttribute.ANIM_OFFSET_GRP,
        }

    @property
    def limb(self) -> MayaEyeLimb:
        return self._limb

    @property
    def build_grp(self):
        return self.limb.get_single(EyeLimbAttribute.BUILD_GRP)

    @property
    def build_crv_grp(self):
        return self.limb.get_single(EyeLimbAttribute.BUILD_CRV_GRP)

    @property
    def build_surf_grp(self):
        return self.limb.get_single(EyeLimbAttribute.BUILD_SURF_GRP)

    def _connect_attributes(self):
        """
        Connect control attributes
        """
        mdl = self._create_node(MayaDgType.MULT_DOUBLE_LINEAR, 'guide_size')
        pm.connectAttr(self.limb.eye_radius_attr, f'{mdl}.i1')
        pm.connectAttr(self.limb.loc_size_attr, f'{mdl}.i2')

        for axis in 'XYZ':
            for shape in self.limb.model.getShapes(type='locator'):
                pm.connectAttr(f'{mdl}.o', f'{shape}.localScale{axis}')

    def _initialize_limb_msh_grp(self):
        try:
            msh_grp = self._create_group('msh', parent=self.root_msh_grp)
            self.connect_single(msh_grp, LimbAttribute.MSH_GRP)

        except NameError as e:
            LOGGER.warning(str(e))
            raise ExistingModError(f'A msh_grp already exists for Limb '
                                   f'{self.unique_label}')

    def _create_msh_system_groups(self):
        # self._init_global_msh_grp()  # disabled - root only.

        # result = self._init_root_system_grp()  # disabled - root only

        self._initialize_limb_msh_grp()
        self._initialize_limb_system_grp()

        build_grp = self._create_group('build', parent=self.limb_system_grp)
        self.connect_single(build_grp, EyeLimbAttribute.BUILD_GRP)

        build_crv_grp = self._create_group('build_crv', parent=self.build_grp)
        self.connect_single(build_crv_grp, EyeLimbAttribute.BUILD_CRV_GRP)

        build_surf_grp = self._create_group('build_surf',
                                            parent=self.build_grp)
        self.connect_single(build_surf_grp, EyeLimbAttribute.BUILD_SURF_GRP)

        revolve_build_crv_grp = self._create_group('revolve_build_crv',
                                                   parent=self.build_crv_grp)
        self.connect_single(revolve_build_crv_grp,
                            EyeLimbAttribute.REVOLVE_BUILD_CRV_GRP)

        loft_build_crv_grp = self._create_group('loft_build_crv',
                                                     parent=self.build_crv_grp)
        self.connect_single(loft_build_crv_grp,
                            EyeLimbAttribute.LOFT_BUILD_CRV_GRP)

        revolved_surf_grp = self._create_group('revolved_surf',
                                                    parent=self.build_surf_grp)
        self.connect_single(revolved_surf_grp,
                            EyeLimbAttribute.REVOLVE_SURF_GRP)

        lofted_surf_grp = self._create_group('lofted_surf',
                                                  parent=self.build_surf_grp)
        self.connect_single(lofted_surf_grp, EyeLimbAttribute.LOFTED_SURF_GRP)

        system_msh_grp = self._create_group('system_msh',
                                            parent=self.limb_system_grp)
        self.connect_single(system_msh_grp, LimbAttribute.SYSTEM_MSH_GRP)

        anim_offset_grp = self._create_group('anim_offset',
                                                  parent=self.limb_system_grp)
        self.connect_single(anim_offset_grp, LimbAttribute.ANIM_OFFSET_GRP)

    # def _set_groups_visibility(self):
    #     for _ in (self.limb_system_grp, self.root.system_grp):
    #         _.visibility.set(False)

    def initialize_eye_loc_hierarchy(self):
        # if self.limb_system_grp:
        #     raise ExistingModError(f'{self.pymel_limbs} already has a built '
        #                            f'Mod system.')

        self._create_msh_system_groups()
        # self._set_groups_visibility()
        matrix_constraint(self.limb.guide_joints[0], self.limb_msh_grp,
                          mo=False)

    def select(self):
        LOGGER.debug(f'{get_(2)}Selecting core...')
        pm.select(self.limb.model, replace=True)

    def build(self):
        if not self.limb.model:
            raise RuntimeError(f'Expected a limb_model, got:'
                               f' {self.limb.model}.')
        self.initialize_eye_loc_hierarchy()
        self._connect_attributes()
        self.select()

    # def delete_old(self, recursive=False):
    #     """
    #     DEPRECATED
    #     TODO - Remove later
    #     Runs usual delete and runs it on every part
    #     :return:
    #     """
    #     LOGGER.info('Running delete mod from EyeModBuilder')
    #     for part in self.parts:
    #         part.delete_mod()
    #     pm.delete(self.limb_msh_grp)
