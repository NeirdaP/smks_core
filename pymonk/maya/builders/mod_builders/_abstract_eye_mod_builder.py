from abc import abstractmethod

import pymel.core as pm
from pymel.core.nodetypes import Transform

from smks_core.pymonk.maya.limb_attributes import LimbAttribute
from smks_core.pymonk.maya.maya_limbs.maya_eye_limb import MayaEyeLimb
from smks_core.python.maths_constants import AXES
from smks_core.maya.rigging.blendshape_tools import add_output_blendshape
from smks_core.maya.shaders import assign_lambert
from smks_core.maya.nodes.shapes.enums import MayaShape
from smks_core.pymonk.maya.builders.abstract_builder import AbstractBuilder


class _AbstractEyeModBuilder(AbstractBuilder):

    def __init__(self, limb):
        super().__init__(limb)

        # if model:
        #     limb_settings = self.limb_settings
        # check_type(limb_settings, LimbSettings, 'limb_settings')

        self._global_builder = None

        self.width_axis_name = [axis for axis in AXES if axis not in (
            self.aim_vector_name, self.up_vector_name)][0]

        limb_settings = self.limb.default_settings
        self.default_eyeball_sections = limb_settings.default_eyeball_sections
        # Shader Colors
        self.colors = limb_settings.colors

    #     self.msh = item_limb_property(f'{self.unique_label}_msh', None)
    #     self.system_msh = item_limb_property(f'{self.unique_label}_system_msh', None)
    #     self.uv_msh = item_limb_property(f'{self.unique_label}_uv_msh', None)
    #
    # system_msh_grp = item_limb_property(LimbAttribute.SYSTEM_MSH_GRP, None)
    # revolve_build_crv_grp = item_limb_property(LimbAttribute.REVOLVE_BUILD_CRV_GRP,None)
    # revolved_surf_grp = item_limb_property(LimbAttribute.REVOLVE_SURF_GRP, None)
    # loft_build_crv_grp = item_limb_property(LimbAttribute.LOFT_BUILD_CRV_GRP, None)
    # eyeball_revolve_crv_node = item_limb_property(LimbAttribute.EYEBALL_REVOLVE_CRV_NODE,
    #                                               None)

    @property
    def limb(self) -> MayaEyeLimb:
        return self._limb

    @property
    def name(self) -> str:
        raise NotImplementedError('Please implement first.')
        return

    @property
    def lofted_surf_grp(self) -> Transform:
        return self.limb.lofted_surf_grp

    @property
    def system_msh_grp(self):
        return self.limb.get_single(LimbAttribute.SYSTEM_MSH_GRP)

    @property
    def revolved_surf_grp(self):
        return self.limb.get_single(LimbAttribute.REVOLVE_SURF_GRP)

    @property
    def loft_build_crv_grp(self):
        return self.limb.get_single(LimbAttribute.LOFT_BUILD_CRV_GRP)

    @property
    def aim_vector_name(self):
        return self.limb.aim_vector_name

    def revolve_build_crv_grp(self):
        return self.limb.get_single(LimbAttribute.REVOLVE_BUILD_CRV_GRP)

    @property
    @abstractmethod
    def eye_part(self):
        pass

    @property
    def build_type(self):
        return self.limb.build_type

    @property
    def increment(self):
        return self.limb.increment

    @property
    def unique_label(self) -> str:
        """
        Returns: <core_name><increment><eye_part>
        """
        core_name = self.build_type
        increment = self.increment
        increment = str(increment) if increment else ''
        return f'{core_name}{increment}_{self.eye_part}'

    def _create_render_msh(self):
        self.msh, bs_node = add_output_blendshape(self.system_msh)
        pm.rename(self.msh, self.get_name(MayaShape.MESH))
        pm.parent(self.msh, self.msh_grp, r=True)

    def _get_shader_name(self, per_eye=False) -> str:
        if per_eye:
            # use complete label including side, eye and eye_part
            return f'{self.unique_label}_lambert'
        else:
            # use only eye_part
            return f'{self.eye_part}_lambert'

    def _assign_shader(self):
        shader_name = self._get_shader_name()
        if not pm.objExists(shader_name):
            shader_color = self.colors.get(self.eye_part)
            self.shader = assign_lambert(self.msh, shader_name,
                                         use_existing=True)
            self.shader.color.set(shader_color)
            return True
        else:
            self.shader = assign_lambert(self.msh, shader_name,
                                         use_existing=True)
        return False

    # @property
    # def msh(self):
    #     return self.limb.elements.get_single(self._msh_name)
    #
    # @msh.setter
    # def msh(self, item):
    #     if item is None:
    #         self.add_attribute(self._msh_name)
    #     else:
    #         self.connect_single_element(item, self._msh_name)

    def set_global_builder(self, global_builder):
        self._global_builder = global_builder

    def delete_mod(self):
        pm.delete(self.msh)
