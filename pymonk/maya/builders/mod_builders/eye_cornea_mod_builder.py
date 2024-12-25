import pymel.core as pm
from pymel.core.nodetypes import Transform

from smks_core.maya.convert_geometries import convert_nurbs_to_poly
from smks_core.maya.nodes.shapes.enums import MayaShape
from smks_core.maya.nodes.shapes.uvs import layout_uvs
from smks_core.pymonk.maya.builders.mod_builders._abstract_eye_mod_builder\
    import _AbstractEyeModBuilder
from smks_core.pymonk.maya.limb_attributes import LimbAttribute
from smks_core.pymonk.maya.maya_limbs.maya_eye_limb import MayaEyeLimb


class EyeCorneaModBuilder(_AbstractEyeModBuilder):
    def __init__(self, limb: MayaEyeLimb):
        super().__init__(limb)
        self.allowed_elements.add(LimbAttribute.CORNEA_SYSTEM_MSH)
        self.definition = self.limb.default_settings.definition

    @property
    def eye_part(self):
        return 'cornea'

    @property
    def system_msh(self):
        return self.limb.get_single(LimbAttribute.CORNEA_SYSTEM_MSH)

    @property
    def msh(self):
        return self.limb.get_single(LimbAttribute.CORNEA_MSH)

    @msh.setter
    def msh(self, msh: Transform):
        self.connect_single(msh, LimbAttribute.CORNEA_MSH)

    @property
    def build_surf_grp(self):
        return self.limb.build_surf_grp

    @property
    def eye_radius_attr(self):
        return self.limb.eye_radius_attr

    def _create_surf(self):
        name = self.get_name(MayaShape.NURBS_SURFACE)
        self.surf, self.surf_node = pm.sphere(ax=self.limb.up_vector,
                                              r=self.limb.radius,
                                              s=self.definition, n=name,
                                              nsp=self.definition, ch=True)
        pm.parent(self.surf, self.build_surf_grp)

    def _connect_control_attributes(self):
        self._add_clone_attrs(LimbAttribute.EYE_RADIUS)
        pm.connectAttr(self.system_grp.eye_radius, self.surf_node.radius)

    def _create_system_msh(self):
        name = self.get_name(MayaShape.MESH, f'system')
        cornea_system_msh = convert_nurbs_to_poly(self.surf, name=name)
        self.connect_single(cornea_system_msh, LimbAttribute.CORNEA_SYSTEM_MSH)
        pm.parent(cornea_system_msh, self.system_msh_grp)

    def build(self):
        self._create_surf()
        self._connect_control_attributes()
        self._create_system_msh()
        self._create_render_msh()
        self._assign_shader()
        layout_uvs(self.system_msh.faces)
