import pymel.core as pm

from smks_core.maya.convert_geometries import convert_nurbs_to_poly
from smks_core.maya.nodes.shapes.enums import MayaShape
from smks_core.pymonk.maya.builders.mod_builders._abstract_eye_mod_builder\
    import _AbstractEyeModBuilder
from smks_core.pymonk.maya.maya_limbs.maya_eye_limb import MayaEyeLimb


class EyeCorneaModBuilder(_AbstractEyeModBuilder):
    def __init__(self, limb: MayaEyeLimb):
        super().__init__(limb)
        self.definition = self.limb.default_settings.definition

    # build_surf_grp = item_limb_property(LimbAttribute.BUILD_SURF_GRP, None)

    @property
    def eye_part(self):
        return 'cornea'

    def _create_surf(self):
        name = self.naming.get_name(MayaShape.NURBS_SURFACE)
        self.surf, self.surf_node = pm.sphere(ax=self.limb.up_vector,
                                              r=self.limb.radius,
                                              s=self.definition, n=name,
                                              nsp=self.definition, ch=True)
        pm.parent(self.surf, self.build_surf_grp)

    def _connect_control_attributes(self):
        self._add_clone_attrs(self.limb.eye_radius_attr)
        pm.connectAttr(self.system_grp.eye_radius, self.surf_node.radius)

    def _create_system_msh(self):
        name = self.naming.get_name(MayaShape.MESH, f'system')
        self.system_msh = convert_nurbs_to_poly(self.surf, name=name)
        pm.parent(self.system_msh, self.limb.system_msh_grp)

    def build(self):
        self._create_surf()
        self._connect_control_attributes()
        self._create_system_msh()
        self._create_render_msh()
        self._assign_shader()
