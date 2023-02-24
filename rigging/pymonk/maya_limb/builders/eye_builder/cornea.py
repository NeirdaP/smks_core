import pymel.core as pm
from smks_core.utils.maya import convert_geometries
from smks_core.utils.maya.shapes import MayaShapes
# from smks_core.utils.python.properties import ctrl_property
from smks_core.rigging.pymonk.maya_limb.builders.eye_builder\
    .eye_parts_builder import EyePartsBuilder
from smks_core.rigging.pymonk.maya_limb.pymel_limb_properties import \
    item_limb_property


class Cornea(EyePartsBuilder):
    _name = 'cornea'
    #  __   __   __   __   ___  __  ___    ___  __
    # |__) |__) /  \ |__) |__  |__)  |  | |__  /__`
    # |    |  \ \__/ |    |___ |  \  |  | |___ .__/
    msh = item_limb_property('{}_msh'.format(_name), None)
    system_msh = item_limb_property('{}_system_msh'.format(_name), None)
    uv_msh = item_limb_property('{}_uv_msh'.format(_name), None)

    #  __   __        __  ___  __        __  ___  __   __
    # /  ` /  \ |\ | /__`  |  |__) |  | /  `  |  /  \ |__)
    # \__, \__/ | \| .__/  |  |  \ \__/ \__,  |  \__/ |  \
    def __init__(self, pymel_limb, limb_settings, global_builder):
        super(Cornea, self).__init__(pymel_limb, limb_settings, global_builder)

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
            self.surf, name=self._get_name(
                MayaShapes.MESH, '{}_system'.format(self.name)))
        pm.parent(self.system_msh, self.system_msh_grp)

    def _connect_control_attributes(self):
        pm.connectAttr(self.eye_radius_attr, self.surf_node.radius)

    #  __        __          __            ___ ___       __   __   __
    # |__) |  | |__) |    | /  `     |\/| |__   |  |__| /  \ |  \ /__`
    # |    \__/ |__) |___ | \__,     |  | |___  |  |  | \__/ |__/ .__/
    def create_msh(self):
        self._create_surf()
        self._create_system_msh()
