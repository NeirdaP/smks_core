import pymel.core as pm
from smks_core.utils.maya.convert_geometries import convert_nurbs_to_poly
from smks_core.utils.maya.attributes import add_attr
from smks_core.utils.maya.shapes import MayaShapes
from smks_core.rigging import tools as rig_tools
from smks_core.rigging.pymonk.maya_limb.builders.eye.eye_parts_builder import\
    EyePartsBuilder
from smks_core.rigging.pymonk.maya_limb.pymel_limb_properties import \
    item_limb_property


class Specular(EyePartsBuilder):
    _name = 'specular'

    #  __   __   __   __   ___  __  ___    ___  __
    # |__) |__) /  \ |__) |__  |__)  |  | |__  /__`
    # |    |  \ \__/ |    |___ |  \  |  | |___ .__/
    msh = item_limb_property('{}_msh'.format(_name), None)
    system_msh = item_limb_property('{}_system_msh'.format(_name), None)
    uv_msh = item_limb_property('{}_uv_msh'.format(_name), None)

    @property
    def specular_voffset_attr(self):
        return pm.Attribute(f'{self.pymel_limb}.{self._name}_vertical_offset')

    @property
    def specular_hoffset_attr(self):
        return pm.Attribute(f'{self.pymel_limb}.{self._name}_horizontal_offset')

    #  __   __        __  ___  __        __  ___  __   __
    # /  ` /  \ |\ | /__`  |  |__) |  | /  `  |  /  \ |__)
    # \__, \__/ | \| .__/  |  |  \ \__/ \__,  |  \__/ |  \
    def __init__(self, pymel_limb, limb_settings, global_builder):
        super(Specular, self).__init__(
            pymel_limb, limb_settings, global_builder)

    #  __   __              ___  ___           ___ ___       __   __   __
    # |__) |__) | \  /  /\   |  |__      |\/| |__   |  |__| /  \ |  \ /__`
    # |    |  \ |  \/  /~~\  |  |___     |  | |___  |  |  | \__/ |__/ .__/
    def _create_build_curves(self):
        circle_nodes = pm.circle(
            sw=5, normal=[-1 * _ for _ in self.up_vector],
            n=self._get_name(MayaShapes.NURBS_CURVE, self.name))
        self.specular_revolve_crv = circle_nodes[0]
        self.specular_revolve_crv_node = circle_nodes[1]
        # self.specular_revolve_crv.rotate.set(0, 180, 0)
        pm.parent(self.specular_revolve_crv, self.revolve_build_crv_grp)

    def create_control_attributes(self):
        # create control attribute
        self.pymel_limb.add_attr('separator', f'{self._name}_controls')
        settings = (
            ('radius', self.default_specular_radius, (0, 10)),
            ('depth_ratio', self.default_specular_depth_ratio, (-10, 10)),
            ('vertical_offset', self.default_specular_voffset, (-10, 10)),
            ('horizontal_offset', self.default_specular_hoffset, (-10, 10)),
        )
        attributes = []
        for label, default_value, (min_value, max_value) in settings:
            attributes.append(
                self.pymel_limb.add_attr('double', f'{self._name}_{label}',
                                         dv=default_value, min_value=min_value,
                                         max_value=max_value))

    def _create_system_attributes(self):
        specular_depth_attr = add_attr(self.system_grp, 'double',
                                       'specular_depth')

    def _connect_system_attributes(self):
        rig_tools.connect_mult(
            input1=self.eye_radius_attr,
            input2=self.specular_depth_ratio_attr,
            output=self.specular_depth_attr,
            naming_convention=self.naming_convention)

        rig_tools.connect_mult(
            input1=self.specular_depth_attr,
            input2=0.1,
            output=self.specular_revolve_crv_node.radius,
            naming_convention=self.naming_convention)
        # pm.connectAttr(
        #     self.specular_depth_attr, self.specular_revolve_crv_node.radius)

    def _create_revolve_surface(self):
        """Create nurbs geometry"""
        revolve_nodes = pm.revolve(
            self.specular_revolve_crv, axis=self.aim_vector,
            sections=self.default_eyeball_sections,
            n=self._get_name(MayaShapes.NURBS_SURFACE, self.name))
        self.specular_revolve_surf = revolve_nodes[0]
        self.specular_revolve_surf_node = revolve_nodes[1]

        # if not self.reverse:
        #     pm.reverseSurface(self.specular_revolve_surf, d=0, ch=True, rpo=1)
        pm.reverseSurface(self.specular_revolve_surf, d=0, ch=True, rpo=1)

        pm.parent(self.specular_revolve_surf, self.revolved_surf_grp)

    def _connect_control_attributes(self):
        self.specular_set_range = self._create_node('setRange', self.name)
        inverted_offset_attrs = []
        for offset_attr in (self.specular_hoffset_attr,
                            self.specular_voffset_attr):
            invert_mdl = self._create_node('multDoubleLinear',
                                          f'{offset_attr}_invert')
            pm.connectAttr(offset_attr, invert_mdl.input1)
            invert_mdl.input2.set(-1)
            inverted_offset_attrs.append(invert_mdl.output)
        self.inverted_specular_hoffset_attr = inverted_offset_attrs[0]
        self.inverted_specular_voffset_attr = inverted_offset_attrs[1]

        # Specular Radius (X Channel)
        pm.connectAttr(
            self.specular_radius_attr,
            self.specular_set_range.valueX)
        self.specular_set_range.oldMinX.set(0)
        self.specular_set_range.oldMaxX.set(10)
        self.specular_set_range.minX.set(0)
        self.specular_set_range.maxX.set(45)
        pm.connectAttr(
            self.specular_set_range.outValueX,
            self.specular_revolve_crv_node.sweep)

        # Specular Horizontal Offset (Y Channel)
        pm.connectAttr(
            self.inverted_specular_hoffset_attr,
            self.specular_set_range.valueY)
        self.specular_set_range.oldMinY.set(-10)
        self.specular_set_range.oldMaxY.set(10)
        self.specular_set_range.minY.set(-45)
        self.specular_set_range.maxY.set(45)
        pm.connectAttr(self.specular_set_range.outValueY,
                       '{}.r{}'.format(self.specular_revolve_surf,
                                       self.abs_up_vector_name))

        # Specular Vertical Offset (Z Channel)
        pm.connectAttr(
            self.inverted_specular_voffset_attr,
            self.specular_set_range.valueZ)
        self.specular_set_range.oldMinZ.set(-10)
        self.specular_set_range.oldMaxZ.set(10)
        self.specular_set_range.minZ.set(-45)
        self.specular_set_range.maxZ.set(45)
        pm.connectAttr(self.specular_set_range.outValueZ,
                       '{}.r{}'.format(self.specular_revolve_surf,
                                       self.width_axis_name))

    def _create_system_msh(self):
        """Create polygon mesh geometry."""
        self.system_msh = convert_nurbs_to_poly(
            self.specular_revolve_surf,
            name=self._get_name(MayaShapes.MESH, '{}_system'.format(self.name)))
        pm.parent(self.system_msh, self.system_msh_grp)

    def _unfold_uvs(self):

        pm.polyAutoProjection(self.system_msh, ch=False)

    #  __        __          __            ___ ___       __   __   __
    # |__) |  | |__) |    | /  `     |\/| |__   |  |__| /  \ |  \ /__`
    # |    \__/ |__) |___ | \__,     |  | |___  |  |  | \__/ |__/ .__/
    def create_msh(self):
        self._create_build_curves()
        self._create_system_attributes()
        self._connect_system_attributes()
        self._create_revolve_surface()
        self._connect_control_attributes()
        self._create_system_msh()
        self._unfold_uvs()
        self._create_render_msh()
        self._assign_shader()
