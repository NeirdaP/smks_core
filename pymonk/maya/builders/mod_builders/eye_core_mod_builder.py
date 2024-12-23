import pymel.core as pm

from smks_core.logging import LOGGER
from smks_core.maya.constraints.tools.pymel import matrix_constraint

from smks_core.pymonk.maya.builders.mod_builders._abstract_eye_mod_builder\
    import _AbstractEyeModBuilder
from smks_core.pymonk.exceptions.builders import ExistingModError
from smks_core.pymonk.maya.limb_attributes import LimbAttribute


class EyeCoreModBuilder(_AbstractEyeModBuilder):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.allowed_elements = {
            LimbAttribute.SYSTEM_NODES,
            LimbAttribute.GLOBAL_GROUPS,

            LimbAttribute.SYSTEM_GRP,
            LimbAttribute.BUILD_GRP,
            LimbAttribute.BUILD_CRV_GRP,
            LimbAttribute.BUILD_SURF_GRP,
            LimbAttribute.REVOLVE_BUILD_CRV_GRP,
            LimbAttribute.LOFT_BUILD_CRV_GRP,
            LimbAttribute.REVOLVE_SURF_GRP,
            LimbAttribute.LOFTED_SURF_GRP,
            LimbAttribute.SYSTEM_MSH_GRP,
            LimbAttribute.ANIM_OFFSET_GRP,
        }

    @property
    def build_grp(self):
        return self.limb.get_single(LimbAttribute.BUILD_GRP)

    @property
    def build_crv_grp(self):
        return self.limb.get_single(LimbAttribute.BUILD_CRV_GRP)

    @property
    def build_surf_grp(self):
        return self.limb.get_single(LimbAttribute.BUILD_SURF_GRP)

    def _connect_attributes(self):
        """
        Connect control attributes
        """
        mdl = self._create_node('multDoubleLinear', 'guide_size')
        pm.connectAttr(self.limb.eye_radius_attr, f'{mdl}.i1')
        pm.connectAttr(self.limb.loc_size_attr, f'{mdl}.i2')

        for axis in 'XYZ':
            for shape in self.limb.model.getShapes(type='locator'):
                pm.connectAttr(f'{mdl}.o', f'{shape}.localScale{axis}')

    def _create_msh_system_groups(self):
        self._init_global_msh_grp()
        self._init_global_system_grp()
        try:
            msh_grp = self._create_group('msh', parent=self.msh_grp)
            self.connect_single(msh_grp, LimbAttribute.MSH_GRP)

        except NameError as e:
            LOGGER.warning(str(e))
            raise ExistingModError(f'A msh_grp already exists for Limb '
                                   f'{self.unique_label}')

        system_grp = self._create_group('system', parent=self.root.system_grp)
        self.connect_single(system_grp, LimbAttribute.SYSTEM_GRP)

        build_grp = self._create_group('build', parent=self.system_grp)
        self.connect_single(build_grp, LimbAttribute.BUILD_GRP)

        build_crv_grp = self._create_group('build_crv', parent=self.build_grp)
        self.connect_single(build_crv_grp, LimbAttribute.BUILD_CRV_GRP)

        build_surf_grp = self._create_group('build_surf',
                                            parent=self.build_grp)
        self.connect_single(build_surf_grp, LimbAttribute.BUILD_SURF_GRP)

        revolve_build_crv_grp = self._create_group('revolve_build_crv',
                                                   parent=self.build_crv_grp)
        self.connect_single(revolve_build_crv_grp,
                            LimbAttribute.REVOLVE_BUILD_CRV_GRP)

        loft_build_crv_grp = self._create_group('loft_build_crv',
                                                     parent=self.build_crv_grp)
        self.connect_single(loft_build_crv_grp,
                            LimbAttribute.LOFT_BUILD_CRV_GRP)

        revolved_surf_grp = self._create_group('revolved_surf',
                                                    parent=self.build_surf_grp)
        self.connect_single(revolved_surf_grp, LimbAttribute.REVOLVE_SURF_GRP)

        lofted_surf_grp = self._create_group('lofted_surf',
                                                  parent=self.build_surf_grp)
        self.connect_single(lofted_surf_grp, LimbAttribute.LOFTED_SURF_GRP)

        system_msh_grp = self._create_group('system_msh',
                                            parent=self.system_grp)
        self.connect_single(system_msh_grp, LimbAttribute.SYSTEM_MSH_GRP)

        anim_offset_grp = self._create_group('anim_offset',
                                                  parent=self.system_grp)
        self.connect_single(anim_offset_grp, LimbAttribute.ANIM_OFFSET_GRP)

    # def _set_groups_visibility(self):
    #     for _ in (self.system_grp, self.root.system_grp):
    #         _.visibility.set(False)

    def initialize_eye_loc_hierarchy(self):
        LOGGER.debug(f'self.side: {self.limb.side}')
        # if self.system_grp:
        #     raise ExistingModError(f'{self.pymel_limbs} already has a built '
        #                            f'Mod system.')

        self._create_msh_system_groups()
        # self._set_groups_visibility()
        LOGGER.debug(f'self.side: {self.limb.side}')
        matrix_constraint(self.limb.guide_joints[0], self.msh_grp, mo=False)

    def build(self):
        if not self.limb.model:
            raise RuntimeError(f'Expected an eye_loc, got: {self.limb.model}.')
        self._connect_attributes()
