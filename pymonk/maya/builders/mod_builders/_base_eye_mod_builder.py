from abc import abstractmethod
from typing import List

import pymel.core as pm
from pymel.core import Attribute
from pymel.core.nodetypes import Transform

from smks_core.logging import get_, LOGGER
from smks_core.maya.convert_geometries import convert_nurbs_to_poly
from smks_core.maya.nodes.attributes.attribute_types import BoolAttr
from smks_core.maya.nodes.attributes.custom_attribute import CustomAttribute
from smks_core.maya.nodes.attributes.duplicate import duplicate_attribute
from smks_core.pymonk.exceptions import PymonkException
from smks_core.pymonk.maya.limb_attributes import LimbAttribute
from smks_core.pymonk.maya.maya_limbs.maya_eye_limb import MayaEyeLimb
from smks_core.python.math_enums import Operation
from smks_core.python.math_tools import get_dv, get_has_min_value
from smks_core.python.maths_constants import AXES
from smks_core.maya.rigging.blendshape_tools import add_output_blendshape
from smks_core.maya.shaders import assign_lambert
from smks_core.maya.nodes.shapes.enums import MayaShape
from smks_core.pymonk.maya.builders.abstract_builder import AbstractBuilder


class _BaseEyeModBuilder(AbstractBuilder):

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

    @property
    def limb(self) -> MayaEyeLimb:
        return self._limb

    @property
    def build_type(self):
        return self.limb.build_type

    @property
    def increment(self):
        return self.limb.increment

    @property
    @abstractmethod
    def eye_part(self):
        ...

    @property
    def unique_label(self) -> str:
        """
        Returns: <core_name><increment><eye_part>
        """
        core_name = self.build_type
        increment = self.increment
        increment = str(increment) if increment else ''
        return f'{core_name}{increment}_{self.eye_part}'

    @property
    def name(self) -> str:
        return self.unique_label

    @property
    def system_msh(self):
        return self.limb.get_single(self.system_msh_attr_name)

    @property
    @abstractmethod
    def msh(self):
        ...

    @msh.setter
    @abstractmethod
    def msh(self, msh: Transform):
        ...

    @property
    def lofted_surf_grp(self) -> Transform:
        return self.limb.lofted_surf_grp

    @property
    def system_msh_grp(self):
        return self.limb.system_msh_grp

    @property
    def revolved_surf_grp(self):
        return self.limb.revolved_surf_grp

    @property
    def loft_build_crv_grp(self):
        return self.limb.loft_build_crv_grp

    @property
    def revolve_build_crv_grp(self):
        return self.limb.revolve_build_crv_grp

    @property
    def eyeball_revolve_crv(self):
        return self.limb.eyeball_revolve_crv

    @property
    def eyeball_revolve_crv_node(self):
        return self.limb.eyeball_revolve_crv_node

    @property
    def anim_offset_grp(self):
        return self.limb.anim_offset_grp

    @property
    def eyeball_revolve_surf(self):
        return self.limb.eyeball_revolve_surf

    @property
    def pupil_revolve_surf(self) -> Attribute:
        return self.limb.pupil_revolve_surf

    @property
    def lofted_surf_attr_name(self) -> CustomAttribute:
        return BoolAttr(f'{self.name}_lofted_surf')

    @property
    def loft_build_crvs_attr_name(self) -> CustomAttribute:
        return BoolAttr(f'{self.name}_loft_build_crvs')

    @property
    def lofted_surf(self) -> Transform:
        return self.limb.get_single(self.lofted_surf_attr_name)

    @lofted_surf.setter
    def lofted_surf(self, element):
        self.limb.connect_single(element, self.lofted_surf_attr_name)

    @property
    def loft_build_crvs(self) -> List[Transform]:
        return self.limb.get_single(self.loft_build_crvs_attr_name)

    @loft_build_crvs.setter
    def loft_build_crvs(self, element):
        self.limb.connect_single(element, self.loft_build_crvs_attr_name)

    @property
    @abstractmethod
    def system_msh_attr_name(self) -> CustomAttribute:
        raise NotImplementedError('Please implement first.')

    @property
    @abstractmethod
    def surf(self):
        raise NotImplementedError('Please implement first')

    def _create_system_msh(self):
        name = self.get_name(MayaShape.MESH, extra_part='system')
        system_msh = convert_nurbs_to_poly(self.surf, name=name)
        self.connect_single(system_msh, self.system_msh_attr_name)
        pm.parent(system_msh, self.system_msh_grp, r=True)

    def _add_clone_attrs(self, limb_attribute: LimbAttribute,
                         operation: Operation=Operation.ADD,
                         factor=None) -> Attribute:
        """
        Duplicate given pymel_limb_attr both onto self.anim_offset_grp and
        self.limb_system_grp.
        original pymel_limb_attr and anim_offset_attr's values are then
        connected to an addDoubleLinear node to sum up their values and then
        connected into the system_grp_attr
        Args:
            limb_attribute: Limb attribute to clone and connect.
            operation: add or mult depending on the desired operation.

        Returns:
            system_grp_attr
        """
        limb_model_attr = self.limb.attribute.get(limb_attribute)
        LOGGER.info(f'{get_(1)}pymel_limb_attr: {limb_model_attr}')
        ln = limb_model_attr.attrName()

        dv = get_dv(operation, factor=factor)
        # dv = pm.addAttr(limb_model_attr, q=True, dv=True)
        kwargs_override = {'hasMinValue': get_has_min_value(operation),
                           'hasMaxValue': False,
                           'dv': dv}

        anim_offset_attr = duplicate_attribute(limb_model_attr,
                                               self.anim_offset_grp,
                                               prefix='',
                                               kwargs_override=kwargs_override)
        anim_offset_attr.set(dv)
        system_grp_attr = duplicate_attribute(limb_model_attr,
                                              self.limb_system_grp,
                                              prefix='')
        LOGGER.info(f'{get_(1)}anim_offset_attr: {anim_offset_attr}')
        LOGGER.info(f'{get_(1)}system_grp_attr: {system_grp_attr}')

        output_attr = self._operate_two_attributes(limb_model_attr,
                                                   anim_offset_attr, ln,
                                                   operation=operation)
        pm.connectAttr(output_attr, system_grp_attr)
        return system_grp_attr

    def _create_render_msh(self):
        self.msh, bs_node = add_output_blendshape(self.system_msh)
        pm.rename(self.msh, self.get_name(MayaShape.MESH))
        pm.parent(self.msh, self.limb_msh_grp, r=True)

    def _create_lofted_surface(self):
        LOGGER.info(f'Creating lofted surface from self.loft_build_crvs: '
                    f'{self.loft_build_crvs}')
        loft_nodes = pm.loft(self.loft_build_crvs, d=1, ch=True,
                             n=self.get_name(MayaShape.NURBS_SURFACE,
                                             extra_part='lofted'))
        self.lofted_surf = loft_nodes[0]
        eyeball_surf_node = loft_nodes[1]

        lofted_surf_grp = self.lofted_surf_grp
        if not lofted_surf_grp:
            raise PymonkException(f'lofted_surf_grp {lofted_surf_grp} not '
                                  f'found.')
        pm.parent(self.lofted_surf, lofted_surf_grp)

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

    def delete_mod(self):
        pm.delete(self.msh)
