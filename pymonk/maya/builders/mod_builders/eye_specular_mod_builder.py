import pymel.core as pm
from pymel.core import Attribute
from pymel.core.nodetypes import Transform

from smks_core.exceptions import AttributeNameError
from smks_core.logging import LOGGER
from smks_core.maya.nodes.attributes.add import add_attr
from smks_core.maya.convert_geometries import convert_nurbs_to_poly
from smks_core.maya.nodes.attributes.enums import MayaAttributeType
from smks_core.maya.nodes.enums import MayaNodeType
from smks_core.maya.nodes.shapes.enums import MayaShape

from smks_core.pymonk.maya.builders.mod_builders._abstract_eye_mod_builder\
    import _AbstractEyeModBuilder
from smks_core.pymonk.maya.limb_attributes import LimbAttribute


class EyeSpecularModBuilder(_AbstractEyeModBuilder):
    def __init__(self, limb):
        super().__init__(limb)
        self.allowed_elements.update({LimbAttribute.SPECULAR_SYSTEM_MSH,
                                      LimbAttribute.SPECULAR_MSH})

    @property
    def eye_part(self):
        return 'specular'

    @property
    def system_msh(self):
        return self.limb.get_single(LimbAttribute.SPECULAR_SYSTEM_MSH)

    @property
    def msh(self):
        return self.limb.get_single(LimbAttribute.SPECULAR_MSH)

    @msh.setter
    def msh(self, msh: Transform):
        self.connect_single(msh, LimbAttribute.SPECULAR_MSH)

    def _create_build_curves(self):
        normal = [-1 * _ for _ in self.up_vector]
        name = self.get_name(MayaShape.NURBS_CURVE)
        circle_nodes = pm.circle(sw=5, normal=normal, n=name)
        self.specular_revolve_crv = circle_nodes[0]
        self.specular_revolve_crv_node = circle_nodes[1]
        # self.specular_revolve_crv.rotate.set(0, 180, 0)
        pm.parent(self.specular_revolve_crv, self.revolve_build_crv_grp)

    def _create_system_attributes(self):
        specular_depth_attr = add_attr(self.system_grp,
                                       MayaAttributeType.DOUBLE,
                                       'specular_depth')
        real_specular_radius_system_grp_attr = add_attr(
                self.system_grp, MayaAttributeType.DOUBLE,
                'real_specular_radius')

    def _connect_system_attributes(self):
        try:
            system_grp_eye_radius_attr = self._add_clone_attrs(
                self.limb.model.eye_radius)
        except AttributeNameError as e:
            LOGGER.warning(str(e))
        system_grp_specular_depth_ratio_attr = self._add_clone_attrs(
            self.limb.model.specular_depth_ratio)

        specular_depth_ratio_mdl = self._create_node(
                MayaNodeType.MULT_DOUBLE_LINEAR, extra_part='depth_ratio')
        self.system_grp.eye_radius.connect(specular_depth_ratio_mdl.input1)
        self.system_grp.specular_depth_ratio.connect(
                specular_depth_ratio_mdl.input2)
        specular_depth_ratio_mdl.output.connect(self.system_grp.specular_depth)

        specular_depth_mdl = self._create_node(MayaNodeType.MULT_DOUBLE_LINEAR,
                                               extra_part='depth')
        self.system_grp.specular_depth.connect(specular_depth_mdl.input1)
        specular_depth_mdl.input2.set(0.1)
        specular_depth_mdl.output.connect(
                self.specular_revolve_crv_node.radius)

    def _create_revolve_surface(self):
        """Create nurbs geometry"""
        revolve_nodes = pm.revolve(self.specular_revolve_crv,
                                   axis=self.aim_vector,
                                   sections=self.default_eyeball_sections,
                                   n=self.get_name(MayaShape.NURBS_SURFACE))
        self.specular_revolve_surf = revolve_nodes[0]
        self.specular_revolve_surf_node = revolve_nodes[1]

        pm.reverseSurface(self.specular_revolve_surf, d=0, ch=True, rpo=1)

        pm.parent(self.specular_revolve_surf, self.revolved_surf_grp)

    def _connect_specular_system_radius_attr(self):
        crv_from_surf = self._create_node('curveFromSurfaceIso',
                                          'system_radius')

        pm.connectAttr(self.specular_revolve_surf.getShape().worldSpace[0],
                       crv_from_surf.inputSurface)
        arc_length_transform = self._create_null('system_radius',
                                                 parent=self.system_grp)
        arc_length = self._create_node(MayaNodeType.ARC_LENGTH_DIMENSION,
                                       'system_radius',
                                       parent=arc_length_transform)
        arc_length.uParamValue.set(self.default_eyeball_sections * .5)
        pm.connectAttr(crv_from_surf.outputCurve, arc_length.nurbsGeometry)
        pm.connectAttr(arc_length.arcLength,
                       self.system_grp.real_specular_radius)

    @staticmethod
    def _get_radius(input: Attribute, set_range):
        """Specular Radius (X Channel)"""
        input.connect(set_range.valueX)
        set_range.oldMinX.set(0)
        set_range.oldMaxX.set(10)
        set_range.minX.set(0)
        set_range.maxX.set(45)
        return set_range.outValueX

    @staticmethod
    def _get_horizontal_offset(input_attr, set_range):
        """Specular Horizontal Offset (Y Channel)"""
        input_attr.connect(set_range.valueY)
        set_range.oldMinY.set(-10)
        set_range.oldMaxY.set(10)
        set_range.minY.set(-45)
        set_range.maxY.set(45)
        return set_range.outValueY

    @staticmethod
    def _get_vertical_offset(input_attr, set_range):
        """Specular Vertical Offset (Z Channel)"""
        input_attr.connect(set_range.valueZ)
        set_range.oldMinZ.set(-10)
        set_range.oldMaxZ.set(10)
        set_range.minZ.set(-45)
        set_range.maxZ.set(45)
        return set_range.outValueZ

    def _connect_control_attributes(self):
        model = self.limb.model
        self._add_clone_attrs(model.specular_radius)
        self._add_clone_attrs(model.specular_horizontal_offset)
        self._add_clone_attrs(model.specular_vertical_offset)

        # input attrs
        sys_radius = self.system_grp.specular_radius
        sys_hoffset = self.system_grp.specular_horizontal_offset
        sys_voffset = self.system_grp.specular_vertical_offset

        neg_sys_hoffset = self._get_negated_attr(sys_hoffset)
        neg_sys_voffset = self._get_negated_attr(sys_voffset)

        # create set range node
        # self.specular_set_range = self._create_node(NodeTypes.SET_RANGE)
        # sr = self.specular_set_range

        # connect set range input attrs
        # specular_radius = self._get_radius(sys_radius, sr)
        # horizontal_offset = self._get_horizontal_offset(neg_sys_hoffset, sr)
        # vertical_offset = self._get_vertical_offset(neg_sys_voffset, sr)

        # remap using remapValue nodes
        specular_radius = self._remap_attr(sys_radius,in_min=0, in_max=10,
                                           out_min=0, out_max=45,
                                           extra_part='radius')

        horizontal_offset = self._remap_attr(neg_sys_hoffset,
                                             in_min=-10, in_max=10,
                                             out_min=-45, out_max=45,
                                             extra_part='horizontal_offset')
        vertical_offset = self._remap_attr(neg_sys_voffset,
                                           in_min=-10, in_max=10,
                                           out_min=-45, out_max=45,
                                           extra_part='vertical_offset')

        # output attrs
        revolve_surf = self.specular_revolve_surf
        hoffset_attr = pm.PyNode(f'{revolve_surf}.r{self.abs_up_vector_name}')
        voffset_attr = pm.PyNode(f'{revolve_surf}.r{self.width_axis_name}')

        # connect set range output attrs
        specular_radius.connect(self.specular_revolve_crv_node.sweep)
        horizontal_offset.connect(hoffset_attr)
        vertical_offset.connect(voffset_attr)

    def _create_system_msh(self):
        """Create polygon mesh geometry."""
        name = self.get_name(MayaShape.MESH, extra_part='system')
        specular_system_msh = convert_nurbs_to_poly(self.specular_revolve_surf,
                                           name=name)
        self.connect_single(specular_system_msh, 
                            LimbAttribute.SPECULAR_SYSTEM_MSH)
        pm.parent(specular_system_msh, self.system_msh_grp)

    def _unfold_uvs(self):
        pm.polyAutoProjection(self.system_msh, ch=False)

    def build(self):
        # self.naming.core_name = f'{self.unique_label}_{self.eye_part}'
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
