import pymel.core as pm

from smks_core.logging import LOGGER
from smks_core.maya.constraints.tools.pymel import matrix_constraint

from smks_core.pymonk.assets.maya.limbs.builders.mod_builders.\
    _abstract_eye_mod_builder import _AbstractEyeModBuilder
from smks_core.pymonk.exceptions import ExistingModError
from smks_core.pymonk.assets.maya.limbs.models.attribute_registry import (
    AttributeRegistry as Ae)


class EyeCoreModBuilder(_AbstractEyeModBuilder):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._DELETE_ATTRIBUTES = {Ae.SYSTEM_NODES, Ae.GLOBAL_GROUPS}

    @property
    def loc_size_attr(self):
        return self.model.loc_size

    @property
    def guide_joint(self):
        return self.guide_joints[0]

    def _connect_attributes(self):
        """
        Connect control attributes
        """
        mdl = self._create_node('multDoubleLinear', 'guide_size')
        pm.connectAttr(self.model.eye_radius, f'{mdl}.i1')
        pm.connectAttr(self.loc_size_attr, f'{mdl}.i2')

        for axis in 'XYZ':
            for shape in self.model.getShapes(type='locator'):
                pm.connectAttr(f'{mdl}.o', f'{shape}.localScale{axis}')

    def _create_msh_system_groups(self):
        self._init_global_msh_grp()
        self._init_global_system_grp()
        try:
            self.msh_grp = self._create_group('msh',
                                              parent=self.global_msh_grp)
        except NameError as e:
            LOGGER.warning(str(e))
            raise ExistingModError(f'A msh_grp already exists for Limb '
                                   f'{self.unique_label}')

        self.system_grp = self._create_group('system',
                                             parent=self.global_system_grp)
        self.build_grp = self._create_group('build',
                                            parent=self.system_grp)
        self.build_crv_grp = self._create_group('build_crv',
                                                parent=self.build_grp)
        self.build_surf_grp = self._create_group('build_surf',
                                                 parent=self.build_grp)
        self.revolve_build_crv_grp = self._create_group(
            'revolve_build_crv', parent=self.build_crv_grp)
        self.loft_build_crv_grp = self._create_group('loft_build_crv',
                                                     parent=self.build_crv_grp)
        self.revolved_surf_grp = self._create_group('revolved_surf',
                                                    parent=self.build_surf_grp)
        self.lofted_surf_grp = self._create_group('lofted_surf',
                                                  parent=self.build_surf_grp)
        self.system_msh_grp = self._create_group('system_msh',
                                                 parent=self.system_grp)
        self.anim_offset_grp = self._create_group('anim_offset',
                                                  parent=self.system_grp)

    def _set_groups_visibility(self):
        for _ in (self.system_grp, self.global_system_grp):
            _.visibility.set(False)

    def initialize_eye_loc_hierarchy(self):
        LOGGER.debug(f'self.side: {self.side}')
        # if self.system_grp:
        #     raise ExistingModError(f'{self.pymel_limbs} already has a built '
        #                            f'Mod system.')

        self._create_msh_system_groups()
        self._set_groups_visibility()
        LOGGER.debug(f'self.side: {self.side}')
        matrix_constraint(self.guide_joint, self.msh_grp, mo=False)

    def build(self):
        if not self.model:
            raise RuntimeError(f'Expected an eye_loc, got: {self.model}.')
        self._connect_attributes()