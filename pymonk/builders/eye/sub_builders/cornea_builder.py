import pymel.core as pm

from smks_core.maya import convert_geometries
from smks_core.maya.shapes import MayaShapes

from smks_core.pymonk.builders.eye.sub_builders._eye_parts_builder import _EyePartsBuilder

from smks_core.pymonk.limbs.maya_limbs.pymel_limbs.pymel_limb_properties import(
    item_limb_property)
from smks_core.pymonk.limbs.maya_limbs.pymel_limbs.typed_attributes import (
    BoolAttr)


class CorneaBuilder(_EyePartsBuilder):
    _name = 'cornea'
    #  __   __   __   __   ___  __  ___    ___  __
    # |__) |__) /  \ |__) |__  |__)  |  | |__  /__`
    # |    |  \ \__/ |    |___ |  \  |  | |___ .__/
    msh = item_limb_property(BoolAttr(f'{_name}_msh'), None)
    system_msh = item_limb_property(BoolAttr(f'{_name}_system_msh'), None)
    uv_msh = item_limb_property(BoolAttr(f'{_name}_uv_msh'), None)

    #  __   __        __  ___  __        __  ___  __   __
    # /  ` /  \ |\ | /__`  |  |__) |  | /  `  |  /  \ |__)
    # \__, \__/ | \| .__/  |  |  \ \__/ \__,  |  \__/ |  \
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    #  __   __              ___  ___           ___ ___       __   __   __
    # |__) |__) | \  /  /\   |  |__      |\/| |__   |  |__| /  \ |  \ /__`
    # |    |  \ |  \/  /~~\  |  |___     |  | |___  |  |  | \__/ |__/ .__/
    def _create_surf(self):
        self.surf, self.surf_node = pm.sphere(
            ax=self.up_vector, r=self.radius,
            s=self.definition, nsp=self.definition, ch=True,
            n=self._get_name(MayaShapes.NURBS_SURFACE, self.name))
        pm.parent(self.surf, self.build_surf_grp)

    def _create_system_msh(self):
        self.system_msh = convert_geometries.convert_nurbs_to_poly(
            self.surf, name=self._get_name(MayaShapes.MESH,
                                           f'{self.name}_system'))
        pm.parent(self.system_msh, self.system_msh_grp)

    def _connect_control_attributes(self):
        self._add_clone_attrs(self.pymel_limb.eye_radius)
        pm.connectAttr(self.system_grp.eye_radius, self.surf_node.radius)

    def _assign_shader(self):
        super()._assign_shader()
        self.shader.transparency.set(self.cornea_transparency)

    def _create_part_anim(self):
        pass

    #  __        __          __            ___ ___       __   __   __
    # |__) |  | |__) |    | /  `     |\/| |__   |  |__| /  \ |  \ /__`
    # |    \__/ |__) |___ | \__,     |  | |___  |  |  | \__/ |__/ .__/
    def create_control_attributes(self):
        raise DeprecationWarning(
            'Please use EyeCorneaLimbInit.create_control_attributes() '
            'method from now on.')
        pass

    def create_msh(self):
        self._create_surf()
        self._connect_control_attributes()
        self._create_system_msh()
        self._create_render_msh()
        self._assign_shader()

    def delete_mod(self):
        pm.delete(self.msh)
