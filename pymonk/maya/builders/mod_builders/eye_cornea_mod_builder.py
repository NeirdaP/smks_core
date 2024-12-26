import pymel.core as pm
from pymel.core.nodetypes import Transform

from smks_core.maya.nodes.shapes.enums import MayaShape
from smks_core.maya.nodes.shapes.uvs import layout_uvs
from smks_core.pymonk.maya.builders.mod_builders._base_eye_mod_builder import (
    _BaseEyeModBuilder)
from smks_core.pymonk.maya.eye_limb_attributes import EyeLimbAttribute
from smks_core.pymonk.maya.maya_limbs.maya_eye_limb import MayaEyeLimb


class EyeCorneaModBuilder(_BaseEyeModBuilder):
    def __init__(self, limb: MayaEyeLimb):
        super().__init__(limb)
        self.allowed_elements.add(EyeLimbAttribute.CORNEA_SYSTEM_MSH)
        self._surf = None

    @property
    def eye_part(self):
        return 'cornea'

    @property
    def msh(self):
        return self.limb.get_single(EyeLimbAttribute.CORNEA_MSH)

    @msh.setter
    def msh(self, msh: Transform):
        self.connect_single(msh, EyeLimbAttribute.CORNEA_MSH)

    @property
    def build_surf_grp(self):
        return self.limb.build_surf_grp

    @property
    def eye_radius_attr(self):
        return self.limb.eye_radius_attr

    @property
    def system_msh_attr_name(self):
        return EyeLimbAttribute.CORNEA_SYSTEM_MSH

    @property
    def surf(self) -> Transform:
        return self._surf

    @surf.setter
    def surf(self, surf: Transform):
        self._surf = surf

    @property
    def definition(self):
        return self.limb.default_settings.definition

    @property
    def cornea_transparency(self):
        return self.limb.default_settings.cornea_transparency

    def _create_surf(self):
        name = self.get_name(MayaShape.NURBS_SURFACE)
        self.surf, self.surf_node = pm.sphere(ax=self.limb.up_vector,
                                              r=self.limb.radius,
                                              s=self.definition, n=name,
                                              nsp=self.definition, ch=True)
        pm.parent(self.surf, self.build_surf_grp)

    def _connect_control_attributes(self):
        self._add_clone_attrs(EyeLimbAttribute.EYE_RADIUS)
        pm.connectAttr(self.limb_system_grp.eye_radius, self.surf_node.radius)

    def _assign_shader(self):
        super()._assign_shader()
        self.shader.transparency.set(self.cornea_transparency)

    def build(self):
        self._create_surf()
        self._connect_control_attributes()
        self._create_system_msh()
        self._create_render_msh()
        self._assign_shader()
        layout_uvs(self.system_msh.faces)
