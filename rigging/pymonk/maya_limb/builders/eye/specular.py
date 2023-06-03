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
        specular_system_radius_attr = add_attr(self.system_grp, 'double',
                                               'specular_radius')

    def _connect_system_attributes(self):
        rig_tools.connect_mult(
            input1=self.eye_radius_attr,
            input2=self.specular_depth_ratio_pymel_limb_attr,
            output=self.specular_depth_system_grp_attr,
            naming_convention=self.naming_convention)

        rig_tools.connect_mult(
            input1=self.specular_depth_system_grp_attr,
            input2=0.1,
            output=self.specular_revolve_crv_node.radius,
            naming_convention=self.naming_convention)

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

    def _connect_specular_system_radius_attr(self):
        crv_from_surf = self._create_node('curveFromSurfaceIso',
                                          'system_radius')

        pm.connectAttr(self.specular_revolve_surf.getShape().worldSpace[0],
                       crv_from_surf.inputSurface)
        arc_length = self._create_node('arcLengthDimension', 'system_radius')
        arc_length.uParamValue.set(self.default_eyeball_sections * .5)
        pm.connectAttr(crv_from_surf.outputCurve, arc_length.nurbsGeometry)
        pm.connectAttr(arc_length.arcLength, self.real_specular_radius_system_grp_attr)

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
            self.specular_radius_pymel_limb_attr,
            self.specular_set_range.valueX)
        self.specular_set_range.oldMinX.set(0)
        self.specular_set_range.oldMaxX.set(10)
        self.specular_set_range.minX.set(0)
        self.specular_set_range.maxX.set(45)
        pm.connectAttr(self.specular_set_range.outValueX,
                       self.specular_revolve_crv_node.sweep)

        # Specular Horizontal Offset (Y Channel)
        pm.connectAttr(self.inverted_specular_hoffset_attr,
                       self.specular_set_range.valueY)
        self.specular_set_range.oldMinY.set(-10)
        self.specular_set_range.oldMaxY.set(10)
        self.specular_set_range.minY.set(-45)
        self.specular_set_range.maxY.set(45)
        pm.connectAttr(self.specular_set_range.outValueY,
                       '{}.r{}'.format(self.specular_revolve_surf,
                                       self.abs_up_vector_name))

        # Specular Vertical Offset (Z Channel)
        pm.connectAttr(self.inverted_specular_voffset_attr,
                       self.specular_set_range.valueZ)
        self.specular_set_range.oldMinZ.set(-10)
        self.specular_set_range.oldMaxZ.set(10)
        self.specular_set_range.minZ.set(-45)
        self.specular_set_range.maxZ.set(45)
        pm.connectAttr(self.specular_set_range.outValueZ,
                       f'{self.specular_revolve_surf}.r{self.width_axis_name}')

    def _create_system_msh(self):
        """Create polygon mesh geometry."""
        self.system_msh = convert_nurbs_to_poly(
            self.specular_revolve_surf,
            name=self._get_name(MayaShapes.MESH, f'{self.name}_system'))
        pm.parent(self.system_msh, self.system_msh_grp)

    def _unfold_uvs(self):

        pm.polyAutoProjection(self.system_msh, ch=False)

    def _get_negated_attr(self, attr_to_negate):
        negate_mdl = self._create_node('multDoubleLinear',
                                       f'{attr_to_negate}_negate')
        pm.connectAttr(attr_to_negate, negate_mdl.input1)
        negate_mdl.input2.set(-1)
        return negate_mdl.output

    def _connect_specular_offset_null(self):
        # get negated radius value
        negated_radius = self._get_negated_attr(self.eye_radius_attr)

        specular_offset_set_range = self._create_node('setRange',
                                                      'specular_offset')
        vertical_offset_attr = self._get_negated_attr(
            self.specular_voffset_attr)

        # Specular Horizontal Offset (X Channel)
        pm.connectAttr(self.specular_hoffset_attr,
                       specular_offset_set_range.valueX)
        pm.connectAttr(self.specular_voffset_attr,
                       specular_offset_set_range.valueZ)

        old_min = -10
        old_max = 10

        specular_offset_set_range.oldMinX.set(old_min)
        specular_offset_set_range.oldMaxX.set(old_max)
        specular_offset_set_range.oldMinZ.set(old_min)
        specular_offset_set_range.oldMaxZ.set(old_max)

        pm.connectAttr(negated_radius, specular_offset_set_range.minX)
        pm.connectAttr(negated_radius, specular_offset_set_range.minZ)

        pm.connectAttr(self.eye_radius_attr, specular_offset_set_range.maxX)
        pm.connectAttr(self.eye_radius_attr, specular_offset_set_range.maxZ)

        pm.connectAttr(specular_offset_set_range.outValueX, self.anim_null.tx)
        negated_out_value_z = self._get_negated_attr(
            specular_offset_set_range.outValueZ)
        pm.connectAttr(negated_out_value_z, self.anim_null.tz)

    def _create_part_anim(self):
        matrix = pm.xform(self.aim_anim, q=True, ws=True, matrix=True)
        self.anim_null = self._create_null('specular_offset_anim',
                                           parent=self.aim_anim,
                                           matrix=matrix)
        self.anim, self.anim_node = pm.circle(
            normal=self.aim_vector, n=self._get_name('controller', self.name))
        pm.parent(self.anim, self.anim_null, relative=True)
        pm.connectAttr(self.real_specular_radius_system_grp_attr, self.anim_node.radius)
        self._connect_specular_offset_null()
        self.anim.r.set(lock=True)

    #  __        __          __            ___ ___       __   __   __
    # |__) |  | |__) |    | /  `     |\/| |__   |  |__| /  \ |  \ /__`
    # |    \__/ |__) |___ | \__,     |  | |___  |  |  | \__/ |__/ .__/
    def create_msh(self):
        self._create_build_curves()
        self._create_system_attributes()
        self._connect_system_attributes()
        self._create_revolve_surface()
        self._connect_specular_system_radius_attr()
        self._connect_control_attributes()
        self._create_system_msh()
        self._unfold_uvs()
        self._create_render_msh()
        self._assign_shader()
