import pymel.core as pm

from smks_core.maya.convert_geometries import convert_nurbs_to_poly
from smks_core.maya.nodes.shapes.enums import MayaShape
from smks_core.pymonk.assets.maya.limbs.builders.mod_builders._abstract_eye_mod_builder import (
    _AbstractEyeModBuilder)
from smks_core.pymonk.assets.maya.limbs.models.attribute_registry import (
    AttributeRegistry as Ae)
from smks_core.pymonk.assets.maya.limbs.models.limb_model_properties import item_limb_property


class EyeCorneaModBuilder(_AbstractEyeModBuilder):
    def __init__(self, model=None, limb_settings=None):
        super().__init__(model=model, limb_settings=limb_settings)
        self.definition = limb_settings.definition

    build_surf_grp = item_limb_property(Ae.BUILD_SURF_GRP, None)

    @property
    def eye_part(self):
        return 'cornea'

    def _create_surf(self):
        name = self._get_name(MayaShape.NURBS_SURFACE)
        self.surf, self.surf_node = pm.sphere(ax=self.up_vector, r=self.radius,
                                              s=self.definition, n=name,
                                              nsp=self.definition, ch=True)
        pm.parent(self.surf, self.build_surf_grp)

    def _connect_control_attributes(self):
        self._add_clone_attrs(self.eye_radius_attr)
        pm.connectAttr(self.system_grp.eye_radius, self.surf_node.radius)

    def _create_system_msh(self):
        name = self._get_name(MayaShape.MESH, f'system')
        self.system_msh = convert_nurbs_to_poly(self.surf, name=name)
        pm.parent(self.system_msh, self.system_msh_grp)

    def build(self):
        self._create_surf()
        self._connect_control_attributes()
        self._create_system_msh()
        self._create_render_msh()
        self._assign_shader()
