import pymel.core as pm

from smks_core.logging import LOGGER

from smks_core.utils.maya.convert_geometries import convert_nurbs_to_poly
from smks_core.utils.maya.attributes import add_attr
from smks_core.exceptions import AttributeNameError
from smks_core.utils.maya.node_types import NodeTypes
from smks_core.utils.maya.shapes import MayaShapes
from smks_core.rigging.pymonk.builders.eye.eye_parts_builder \
    import EyePartsBuilder
from smks_core.rigging.pymonk.limbs.maya_limbs.pymel_limbs.\
    pymel_limb_properties import item_limb_property


class Specular(EyePartsBuilder):
    _name = 'specular'

    #  __   __   __   __   ___  __  ___    ___  __
    # |__) |__) /  \ |__) |__  |__)  |  | |__  /__`
    # |    |  \ \__/ |    |___ |  \  |  | |___ .__/
    msh = item_limb_property(f'{_name}_msh', None)
    system_msh = item_limb_property(f'{_name}_system_msh', None)
    uv_msh = item_limb_property(f'{_name}_uv_msh', None)

    @property
    def specular_voffset_attr(self):
        return pm.Attribute(f'{self.pymel_limb}.{self._name}_vertical_offset')

    #  __   __        __  ___  __        __  ___  __   __
    # /  ` /  \ |\ | /__`  |  |__) |  | /  `  |  /  \ |__)
    # \__, \__/ | \| .__/  |  |  \ \__/ \__,  |  \__/ |  \
    def __init__(self, pymel_limb, limb_settings, global_builder):
        super(Specular, self).__init__(pymel_limb, limb_settings,
                                       global_builder)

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
            ('radius', self.default_specular_radius, (0.001, 10)),
            ('depth_ratio', self.default_specular_depth_ratio, (-10, 10)),
            ('vertical_offset', self.default_specular_voffset, (-10, 10)),
            ('horizontal_offset', self.default_specular_hoffset, (-10, 10)),
        )
        attributes = []
        for label, default_value, (min_value, max_value) in settings:
            attributes.append(self.pymel_limb.add_attr('double',
                                                       f'{self._name}_{label}',
                                                       dv=default_value,
                                                       min_value=min_value,
                                                       max_value=max_value))

    def _create_system_attributes(self):
        specular_depth_attr = add_attr(self.system_grp, 'double',
                                       'specular_depth')
        real_specular_radius_system_grp_attr = add_attr(self.system_grp,
                                                        'double',
                                                        'real_specular_radius')

    def _connect_system_attributes(self):
        try:
            system_grp_eye_radius_attr = self._add_clone_attrs(
                self.pymel_limb.eye_radius)
        except AttributeNameError as e:
            LOGGER.warning(str(e))
        system_grp_specular_depth_ratio_attr = self._add_clone_attrs(
            self.pymel_limb.specular_depth_ratio)

        specular_depth_ratio_mdl = self._create_node('multDoubleLinear',
                                                     'specular_depth_ratio')
        pm.connectAttr(self.system_grp.eye_radius,
                       specular_depth_ratio_mdl.input1)
        pm.connectAttr(self.system_grp.specular_depth_ratio,
                       specular_depth_ratio_mdl.input2)
        pm.connectAttr(specular_depth_ratio_mdl.output,
                       self.system_grp.specular_depth)

        specular_depth_mdl = self._create_node('multDoubleLinear',
                                               'specular_depth')
        pm.connectAttr(self.system_grp.specular_depth,
                       specular_depth_mdl.input1)
        specular_depth_mdl.input2.set(0.1)
        pm.connectAttr(specular_depth_mdl.output,
                       self.specular_revolve_crv_node.radius)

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
        arc_length_transform = self._create_null('system_radius',
                                                 parent=self.system_grp)
        arc_length = self._create_node(NodeTypes.ARC_LENGTH_DIMENSION,
                                       'system_radius',
                                       parent=arc_length_transform)
        arc_length.uParamValue.set(self.default_eyeball_sections * .5)
        pm.connectAttr(crv_from_surf.outputCurve, arc_length.nurbsGeometry)
        pm.connectAttr(arc_length.arcLength,
                       self.system_grp.real_specular_radius)

    def _connect_control_attributes(self):
        self._add_clone_attrs(self.pymel_limb.specular_radius)
        self._add_clone_attrs(self.pymel_limb.specular_horizontal_offset)
        self._add_clone_attrs(self.pymel_limb.specular_vertical_offset)

        self.specular_set_range = self._create_node('setRange', self.name)

        inverted_specular_hoffset_attr = self._get_negated_attr(
            self.system_grp.specular_horizontal_offset)
        inverted_specular_voffset_attr = self._get_negated_attr(
            self.system_grp.specular_vertical_offset)

        # Specular Radius (X Channel)
        pm.connectAttr(self.system_grp.specular_radius,
                       self.specular_set_range.valueX)
        self.specular_set_range.oldMinX.set(0)
        self.specular_set_range.oldMaxX.set(10)
        self.specular_set_range.minX.set(0)
        self.specular_set_range.maxX.set(45)
        pm.connectAttr(self.specular_set_range.outValueX,
                       self.specular_revolve_crv_node.sweep)

        # Specular Horizontal Offset (Y Channel)
        pm.connectAttr(inverted_specular_hoffset_attr,
                       self.specular_set_range.valueY)
        self.specular_set_range.oldMinY.set(-10)
        self.specular_set_range.oldMaxY.set(10)
        self.specular_set_range.minY.set(-45)
        self.specular_set_range.maxY.set(45)
        pm.connectAttr(self.specular_set_range.outValueY,
                       f'{self.specular_revolve_surf}'
                       f'.r{self.abs_up_vector_name}')

        # Specular Vertical Offset (Z Channel)
        pm.connectAttr(inverted_specular_voffset_attr,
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

    def _connect_specular_offset_null(self):
        """
        Connect the PymelLimb's specular offset attributes into the anim_null's
        translation to mimic the default placement of the actual specular on the
        controller's default position.
        """
        # get negated radius value
        negated_radius = self._get_negated_attr(self.eye_radius_attr)

        specular_offset_set_range = self._create_node('setRange',
                                                      'specular_offset')

        # Specular Horizontal Offset (X Channel)
        pm.connectAttr(self.pymel_limb.specular_horizontal_offset,
                       specular_offset_set_range.valueX)
        pm.connectAttr(self.pymel_limb.specular_vertical_offset,
                       specular_offset_set_range.valueZ)

        old_min = -10
        old_max = 10

        specular_offset_set_range.oldMinX.set(old_min)
        specular_offset_set_range.oldMaxX.set(old_max)
        specular_offset_set_range.oldMinZ.set(old_min)
        specular_offset_set_range.oldMaxZ.set(old_max)

        pm.connectAttr(negated_radius, specular_offset_set_range.minX)
        pm.connectAttr(negated_radius, specular_offset_set_range.minZ)

        pm.connectAttr(self.pymel_limb.eye_radius,
                       specular_offset_set_range.maxX)
        pm.connectAttr(self.pymel_limb.eye_radius,
                       specular_offset_set_range.maxZ)

        pm.connectAttr(specular_offset_set_range.outValueX, self.anim_null.tx)
        negated_out_value_z = self._get_negated_attr(
            specular_offset_set_range.outValueZ)
        pm.connectAttr(negated_out_value_z, self.anim_null.tz)

    def _create_part_anim(self):
        matrix = pm.xform(self.aim_anim, q=True, ws=True, matrix=True)
        self.anim_null = self._create_null('specular_offset_anim',
                                           parent=self.aim_anim,
                                           matrix=matrix)
        # self.anim, self.anim_node = pm.circle(
        #     normal=self.aim_vector, n=self._get_name('controller', self.name))
        self.anim, self.anim_node = self._create_circle_anim(
            self.name, shape_direction=self.aim_vector,
            parent=self.anim_null, parent_controller=self.aim_anim,
            matrix=matrix)
        pm.connectAttr(self.system_grp.real_specular_radius,
                       self.anim_node.radius)
        self._connect_specular_offset_null()
        self.anim.r.set(lock=True)

        negated_translate_z = self._get_negated_attr(self.anim.translateZ)

        specular_anim_offset_set_range = self._create_node(
            'setRange', 'specular_anim_offset')

        # Specular Horizontal Offset (X Channel)
        pm.connectAttr(self.anim.translateX,
                       specular_anim_offset_set_range.valueX)
        pm.connectAttr(negated_translate_z,
                       specular_anim_offset_set_range.valueZ)

        min_value = -10
        max_value = 10

        negated_eye_radius_attr = self._get_negated_attr(self.eye_radius_attr)
        pm.connectAttr(negated_eye_radius_attr,
                       specular_anim_offset_set_range.oldMinX)
        pm.connectAttr(negated_eye_radius_attr,
                       specular_anim_offset_set_range.oldMinZ)
        pm.connectAttr(self.system_grp.eye_radius,
                       specular_anim_offset_set_range.oldMaxX)
        pm.connectAttr(self.system_grp.eye_radius,
                       specular_anim_offset_set_range.oldMaxZ)

        specular_anim_offset_set_range.minX.set(min_value)
        specular_anim_offset_set_range.maxX.set(max_value)
        specular_anim_offset_set_range.minZ.set(min_value)
        specular_anim_offset_set_range.maxZ.set(max_value)

        pm.connectAttr(specular_anim_offset_set_range.outValueX,
                       self.anim_offset_grp.specular_horizontal_offset)
        pm.connectAttr(specular_anim_offset_set_range.outValueZ,
                       self.anim_offset_grp.specular_vertical_offset)
        # ---

        specular_radius_attr = add_attr(self.anim, 'double', 'radius')
        pm.connectAttr(specular_radius_attr,
                       self.anim_offset_grp.specular_radius)
        specular_depth_attr = add_attr(self.anim, 'double', 'depth')
        pm.connectAttr(specular_depth_attr,
                       self.anim_offset_grp.specular_depth_ratio)
        specular_display_attr = add_attr(self.anim, 'bool', 'display', dv=True)
        pm.connectAttr(specular_display_attr, self.msh.v)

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

    def delete_mod(self):
        pm.delete(self.msh)
