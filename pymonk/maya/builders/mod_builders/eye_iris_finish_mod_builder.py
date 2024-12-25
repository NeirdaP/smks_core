from typing import Union

import pymel.core as pm
from pymel.core import Attribute
from pymel.core.nodetypes import Transform, Loft

from smks_core.maya.convert_geometries import convert_nurbs_to_poly
from smks_core.maya.nodes.attributes.custom_attribute import CustomAttribute
from smks_core.maya.nodes.attributes.get.pymel import (
    get_pymel_attribute_instance)
from smks_core.maya.nodes.enums import MayaNodeType
from smks_core.maya.nodes.shapes.enums import MayaShape
from smks_core.pymonk.maya.builders.mod_builders.eye_iris_mod_builder import (
    EyeIrisModBuilder)
from smks_core.pymonk.maya.limb_attributes import LimbAttribute
from smks_core.python.math_enums import Operation


class EyeIrisFinishModBuilder(EyeIrisModBuilder):
    def __init__(self, limb):
        super().__init__(limb)
        self.allowed_elements.update({LimbAttribute.IRIS_SYSTEM_MSH,
                                      LimbAttribute.EYEBALL_LOFT_BUILD_CRVS})

    @property
    def msh_grp(self):
        return self.limb.msh_grp

    @property
    def iris_system_outer_loft_build_crv(self) -> Transform:
        return self.limb.iris_system_outer_loft_build_crv

    @property
    def iris_outer_depth_pymel_limb_attr(self) -> Attribute:
        return self.limb.iris_outer_depth_pymel_limb_attr

    @property
    def iris_radius_offset_pymel_limb_attr(self) -> Attribute:
        return self.limb.iris_radius_offset_pymel_limb_attr

    @property
    def iris_height_pymel_limb_attr(self) -> Attribute:
        return self.limb.iris_height_pymel_limb_attr

    @property
    def iris_width_pymel_limb_attr(self) -> Attribute:
        return self.limb.iris_width_pymel_limb_attr

    @property
    def iris_system_outer_loft_build_crv_node(self) -> Loft:
        return self.limb.iris_system_outer_loft_build_crv_node

    @property
    def iris_fade_attr(self) -> Attribute:
        return self.limb.iris_fade_attr

    def get_system_attr(
            self, attribute_name: Union[CustomAttribute, str]) -> Attribute:
        return get_pymel_attribute_instance(self.limb.model, attribute_name)

    def _create_iris_inner_loft_build_curve(self):
        """
        Has to be called AFTER Pupil creation since it depends on it.
        Create iris inner curve so that a loft can be applied on it.
        """
        crv, node = pm.duplicateCurve(
            self.pupil_revolve_surf.u[0.0], ch=True, rn=0, local=0,
            n=self.get_name(MayaShape.NURBS_CURVE, 'iris_inner_loft_build'))
        self.iris_inner_loft_build_crv = pm.PyNode(crv)
        duplicate_curve_node = pm.PyNode(node)

        # self.iris_inner_loft_build_crv.rotateX.set(180)
        duplicate_curve_node.relativeValue.set(True)
        pm.parent(self.iris_inner_loft_build_crv, self.loft_build_crv_grp)

    def _create_system_lofted_surface(self):
        """
        Create system lofted surface that will guide final iri outer loft build
        curve.
        """
        curves = [self.iris_system_outer_loft_build_crv,
                  self.iris_inner_loft_build_crv]
        name = self.get_name(MayaShape.NURBS_SURFACE, 'iris_lofted')
        loft_nodes = pm.loft(curves, d=1, ch=True, n=name)

        self.iris_system_lofted_surf = loft_nodes[0]
        self.iris_system_lofted_surf_node = loft_nodes[1]
        pm.parent(self.iris_system_lofted_surf, self.lofted_surf_grp)

    def _create_iris_outer_loft_build_curve(self):
        """Create iris outer curve so that a loft can be applied on it."""
        crv, node = pm.duplicateCurve(
            self.iris_system_lofted_surf.u[0.0], ch=True, rn=0, local=0,
            n=self.get_name(MayaShape.NURBS_CURVE, 'iris_outer_loft_build'))
        self.iris_outer_loft_build_crv = pm.PyNode(crv)
        self.iris_outer_loft_build_crv_node = pm.PyNode(node)

        # self.iris_inner_loft_build_crv.rotateX.set(180)
        self.iris_outer_loft_build_crv_node.relativeValue.set(True)
        pm.parent(self.iris_outer_loft_build_crv, self.loft_build_crv_grp)

    def _create_lofted_surface(self):
        """Create lofted surface that will then be converted to polygon mesh"""
        loft_nodes = pm.loft(
            (self.iris_outer_loft_build_crv, self.iris_inner_loft_build_crv),
            d=1, ch=True, n=self.get_name(MayaShape.NURBS_SURFACE,
                                          'iris_lofted'))
        self.iris_lofted_surf = loft_nodes[0]
        self.iris_lofted_surf_node = loft_nodes[1]
        pm.parent(self.iris_lofted_surf, self.lofted_surf_grp)

    def _create_system_msh(self):
        name = self.get_name(MayaShape.MESH, f'{self.name}_system')
        iris_system_msh = convert_nurbs_to_poly(self.iris_lofted_surf,
                                               name=name)
        self.connect_single(iris_system_msh, LimbAttribute.IRIS_SYSTEM_MSH)
        pm.parent(iris_system_msh, self.msh_grp)

    def _unfold_uvs(self):
        pm.polyProjection(self.system_msh.faces, ch=False, type='Planar',
                          ibd=True, md=self.aim_vector_name)

    def _finish_connect_control_attributes(self):
        """
        Clone the PymelLimb attributes that modifies the iris and connected the
        resulting system_attr into the appropriate graph nodes
        """
        # self.iris_outer_depth_pymel_limb_attr
        iris_outer_depth_system_grp_attr = self._add_clone_attrs(
                LimbAttribute.IRIS_OUTER_DEPTH)
        # self.iris_radius_offset_pymel_limb_attr
        iris_radius_offset_system_grp_attr = self._add_clone_attrs(
            LimbAttribute.IRIS_RADIUS_OFFSET)
        # self.iris_height_pymel_limb_attr
        iris_height_system_grp_attr = self._add_clone_attrs(
            LimbAttribute.IRIS_HEIGHT, operation=Operation.MULT, factor=.1)
        # self.iris_width_pymel_limb_attr
        iris_width_system_grp_attr = self._add_clone_attrs(
            LimbAttribute.IRIS_WIDTH, operation=Operation.MULT, factor=.1)

        set_range = self._create_node(MayaNodeType.SET_RANGE, 'iris_outer')

        # Iris Outer Depth (X channel)
        pm.connectAttr(self.system_grp.iris_outer_depth, set_range.valueX)
        set_range.oldMinX.set(-10)
        set_range.oldMaxX.set(0)
        set_range.minX.set(0.9)
        set_range.maxX.set(1.0)
        pm.connectAttr(set_range.outValueX,
                       self.iris_system_outer_loft_build_crv_node.isoparmValue)

        # Iris Height (Y channel)
        pm.connectAttr(self.system_grp.iris_radius_offset, set_range.valueY)
        set_range.oldMinY.set(0)
        set_range.oldMaxY.set(10)
        set_range.minY.set(0.0)
        set_range.maxY.set(1.0)
        pm.connectAttr(set_range.outValueY,
                       self.iris_outer_loft_build_crv_node.isoparmValue)

        set_range = self._create_node('setRange', 'iris_width_height')

        # Iris Width (X channel)
        pm.connectAttr(self.system_grp.iris_width, set_range.valueX)
        set_range.oldMinX.set(0)
        set_range.oldMaxX.set(10)
        set_range.minX.set(0.0)
        set_range.maxX.set(1.0)
        pm.connectAttr(set_range.outValueX,
                       self.iris_outer_loft_build_crv.scaleX)

        # Iris Height (Z channel)
        pm.connectAttr(self.system_grp.iris_height, set_range.valueZ)
        set_range.oldMinZ.set(0)
        set_range.oldMaxZ.set(10)
        set_range.minZ.set(0.0)
        set_range.maxZ.set(1.0)
        pm.connectAttr(set_range.outValueZ,
                       self.iris_outer_loft_build_crv.scaleZ)

    def _create_iris_fade_curve(self):
        iris_fade_crv, self.iris_fade_crv_node = pm.duplicateCurve(
            self.iris_lofted_surf.u[0.0],
            ch=True,
            rn=0,
            local=0,
            n=self.get_name(MayaShape.NURBS_CURVE, LimbAttribute.IRIS_FADE))
        iris_fade_crv = pm.PyNode(iris_fade_crv)
        self.iris_fade_crv_node = pm.PyNode(self.iris_fade_crv_node)
        self.iris_fade_crv_node.relativeValue.set(True)
        # self.iris_fade_crv_node.isoparmValue.set(0.5)
        # self.eyeball_loft_build_crvs.append(iris_fade_crv)
        self.connect_multi(iris_fade_crv,
                           LimbAttribute.EYEBALL_LOFT_BUILD_CRVS)

        pm.parent(iris_fade_crv, self.loft_build_crv_grp)

    def _connect_iris_fade_attribute(self):
        attr = LimbAttribute.IRIS_FADE
        node_type = MayaNodeType.MULT_DOUBLE_LINEAR
        system_iris_fade_attr = self._add_clone_attrs(attr)
        iris_fade_mdl = self._create_node(node_type, attr)
        pm.connectAttr(self.get_system_attr(attr), iris_fade_mdl.input1)
        iris_fade_mdl.input2.set(0.1)
        pm.connectAttr(iris_fade_mdl.output,
                       self.iris_fade_crv_node.isoparmValue)

    def build(self):
        """Callback that allows pupil class to trigger iris finish creation."""
        self._create_iris_inner_loft_build_curve()
        self._create_system_lofted_surface()
        self._create_iris_outer_loft_build_curve()
        self._create_lofted_surface()
        self._create_system_msh()
        self._unfold_uvs()
        self._finish_connect_control_attributes()
        self._create_iris_fade_curve()
        self._connect_iris_fade_attribute()

        # self.global_builder.finish_eyeball_creation()

        # TODO - Mode these after the EyeEyeballFinishModBuilder is executed.
        self._create_render_msh()
        self._assign_shader()
