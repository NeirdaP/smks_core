from abc import abstractmethod

import pymel.core as pm
from pymel.core import Attribute

from smks_core.src.logging.singletons import LOGGER
from smks_core.src.maya.nodes.dag.shapes.convert_geometries import convert_nurbs_to_poly
from smks_core.src.maya.nodes.dag.shapes.enums import MayaShapeType
from smks_core.src.maya.shaders import assign_lambert
from smks_core.src.pymonk.core.maya.builders.eye.enums import EyePart
from smks_core.src.pymonk.core.maya.builders.maya_builder import MayaBuilder
from smks_core.src.pymonk.core.maya.limbs.attributes.eye_limb_attributes import EyeLimbAttribute
from smks_core.src.pymonk.core.maya.maya_limbs.maya_eye_limb import MayaEyeLimb


class EyePartMixin(MayaBuilder):

    @property
    def limb(self) -> MayaEyeLimb:
        return self._limb

    @property
    @abstractmethod
    def eye_part(self):
        ...

    @property
    @abstractmethod
    def msh_attribute(self) -> EyeLimbAttribute:
        ...

    @property
    @abstractmethod
    def system_msh_attr_name(self) -> EyeLimbAttribute:
        ...

    @property
    def surf(self):
        raise NotImplementedError('Please implement surf property.')

    @property
    def msh(self):
        return self.limb.get_single(self.msh_attribute)

    @msh.setter
    def msh(self, msh: pm.nt.Transform):
        self.connect_single(msh, self.msh_attribute)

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
    def system_msh(self):
        return self.limb.get_single(self.system_msh_attr_name)

    @system_msh.setter
    def system_msh(self, system_msh):
        self.limb.connect_single(system_msh, self.system_msh_attr_name)

    @property
    def colors(self):
        return self.limb.default_settings.colors

    @property
    def system_msh_grp(self):
        return self.limb.system_msh_grp

    def _get_shader_name(self, per_eye=False) -> str:
        if per_eye:
            # use complete label including side, eye and eye_part
            return f'{self.unique_label}_lambert'
        else:
            # use only eye_part
            return f'{self.eye_part}_lambert'

    def _assign_shader(self):
        shader_name = self._get_shader_name()
        msh_name = f'{self.msh}'
        if not pm.objExists(shader_name):
            shader_color = self.colors.get(self.eye_part)
            self.shader = assign_lambert([msh_name, ], shader_name,
                                         use_existing=True)
            self.shader.color.set(shader_color)
            return True
        else:
            self.shader = assign_lambert([msh_name, ], shader_name,
                                         use_existing=True)
        return False

    def _create_system_msh(self):
        name = self.get_name(MayaShapeType.MESH, extra_part='system')
        self.system_msh = convert_nurbs_to_poly(self.surf, name=name)
        LOGGER.info(f'self.system_msh: {self.system_msh}')
        pm.parent(self.system_msh, self.system_msh_grp, r=True)

    def delete(self):
        pm.delete(self.msh)

class CorneaMixin(EyePartMixin):
    @property
    def eye_part(self):
        return EyePart.CORNEA.value

    @property
    def msh_attribute(self):
        return EyeLimbAttribute.CORNEA_MSH

    @property
    def system_msh_attr_name(self):
        return EyeLimbAttribute.CORNEA_SYSTEM_MSH


class EyeballMixin(EyePartMixin):
    @property
    def eye_part(self):
        return EyePart.EYEBALL.value

    @property
    def msh_attribute(self):
        return EyeLimbAttribute.EYEBALL_MSH

    @property
    def system_msh_attr_name(self):
        return EyeLimbAttribute.EYEBALL_SYSTEM_MSH


class IrisMixin(EyePartMixin):
    @property
    def eye_part(self):
        return EyePart.IRIS.value

    @property
    def msh_attribute(self):
        return EyeLimbAttribute.IRIS_MSH

    @property
    def system_msh_attr_name(self):
        return EyeLimbAttribute.IRIS_SYSTEM_MSH


class PupilMixin(EyePartMixin):
    @property
    def eye_part(self):
        return EyePart.PUPIL.value

    @property
    def msh_attribute(self):
        return EyeLimbAttribute.PUPIL_MSH

    @property
    def system_msh_attr_name(self):
        return EyeLimbAttribute.PUPIL_SYSTEM_MSH


class SpecularMixin(EyePartMixin):
    @property
    def eye_part(self):
        return EyePart.SPECULAR.value

    @property
    def msh_attribute(self):
        return EyeLimbAttribute.SPECULAR_MSH

    @property
    def system_msh_attr_name(self):
        return EyeLimbAttribute.SPECULAR_SYSTEM_MSH

    @property
    def specular_depth_attr(self) -> Attribute:
        attribute_name = EyeLimbAttribute.SPECULAR_DEPTH
        return pm.PyNode(f'{self.limb.system_grp}.{attribute_name}')

    @property
    def real_specular_radius_attr(self) -> Attribute:
        attribute_name = EyeLimbAttribute.REAL_SPECULAR_RADIUS
        return pm.PyNode(f'{self.limb.system_grp}.{attribute_name}')
