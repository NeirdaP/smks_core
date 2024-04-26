import pymel.core as pm

from smks_core.maya import convert_geometries
from smks_core.maya.attributes.add import add_attr
from smks_core.maya.shapes import MayaShapes

from smks_core.pymonk.builders.eye.sub_builders._eye_parts_builder import (
    _EyePartsBuilder)
from smks_core.pymonk.limbs.maya_limbs.model.model_attributes import (
    AttributesEnum as Ae)
from smks_core.pymonk.limbs.maya_limbs.pymel_limbs.typed_attributes \
    import (BoolAttr, SeparatorAttr, DoubleAttr, )
from smks_core.pymonk.limbs.maya_limbs.pymel_limbs.pymel_limb_properties import item_limb_property



class IrisBuilder(_EyePartsBuilder):
    _name = 'iris'
    #  __   __        __  ___  __        __  ___  __   __
    # /  ` /  \ |\ | /__`  |  |__) |  | /  `  |  /  \ |__)
    # \__, \__/ | \| .__/  |  |  \ \__/ \__,  |  \__/ |  \
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    #  __   __   __   __   ___  __  ___    ___  __
    # |__) |__) /  \ |__) |__  |__)  |  | |__  /__`
    # |    |  \ \__/ |    |___ |  \  |  | |___ .__/
    # # Local properties
    # single item properties
    eyeball_revolve_crv_node = item_limb_property(
        Ae.EYEBALL_REVOLVE_CRV_NODE, None)
    iris_inner_loft_build_crv = item_limb_property(
        Ae.IRIS_INNER_LOFT_BUILD_CRV, None)
    iris_outer_loft_build_crv = item_limb_property(
        Ae.IRIS_OUTER_LOFT_BUILD_CRV, None)
    iris_system_outer_loft_build_crv = item_limb_property(
        Ae.IRIS_SYSTEM_OUTER_LOFT_BUILD_CRV, None)

    msh = item_limb_property(BoolAttr(f'{_name}_msh'), None)
    system_msh = item_limb_property(BoolAttr(f'{_name}_system_msh'), None)
    uv_msh = item_limb_property(BoolAttr(f'{_name}_uv_msh'), None)

    #  __   __              ___  ___           ___ ___       __   __   __
    # |__) |__) | \  /  /\   |  |__      |\/| |__   |  |__| /  \ |  \ /__`
    # |    |  \ |  \/  /~~\  |  |___     |  | |___  |  |  | \__/ |__/ .__/
    def create_control_attributes(self):
        """
        Create PymelLimb attributes to control the iris settings
        """
        raise DeprecationWarning(
            'Please use EyeIrisLimbInit.create_control_attributes() '
            'method from now on.')
        # # create control attribute
        # self.add_attribute(SeparatorAttr(f'{self._name}_controls'))
        # settings = (
        #     ('radius', self.default_iris_radius, (0, 10)),
        #     ('fade', self.default_iris_fade, (0, 10)),
        #     ('radius_offset', self.default_iris_radius_offset, (0, 10)),
        #     ('inner_depth', self.default_iris_inner_depth, (-10, 10)),
        #     ('outer_depth', self.default_iris_outer_depth, (-10, 10)),
        #     ('width', self.default_iris_width, (0, 10)),
        #     ('height', self.default_iris_height, (0, 10)),
        # )
        # for label, default_value, (min_value, max_value) in settings:
        #     model_attr = DoubleAttr(f'{self._name}_{label}',
        #                             min_value=min_value, max_value=max_value,
        #                             dv=default_value)
        #     self.add_attribute(model_attr)

    def _connect_control_attributes(self):
        system_iris_radius_attr = self._add_clone_attrs(
            self.iris_radius_pymel_limb_attr)

        # connect attributes
        set_range = self._create_node('setRange', 'iris_revolve')

        # Iris Radius (X channel)
        pm.connectAttr(system_iris_radius_attr, set_range.valueX)
        set_range.oldMinX.set(0)
        set_range.oldMaxX.set(10)
        set_range.minX.set(180)
        set_range.maxX.set(90)
        pm.connectAttr(set_range.outValueX, self.eyeball_revolve_crv_node.sweep)

    def _create_system_attributes(self):
        iris_depth_min_attr = add_attr(self.system_grp, 'double',
                                       'iris_depth_min')
        iris_depth_max_attr = add_attr(self.system_grp, 'double',
                                       'iris_depth_max')

    def _connect_system_attributes(self):
        # Min
        iris_depth_min_add = self._create_node('addDoubleLinear',
                                               'iris_depth_min')
        iris_depth_min_mult = self._create_node('multDoubleLinear',
                                                'iris_depth_min')

        pm.connectAttr(self.system_grp.eyeball_tip, iris_depth_min_add.input1)
        iris_depth_min_mult.input1.set(-.5)
        pm.connectAttr(self.system_grp.real_eyeball_radius,
                       iris_depth_min_mult.input2)
        pm.connectAttr(iris_depth_min_mult.output, iris_depth_min_add.input2)
        pm.connectAttr(iris_depth_min_add.output,
                       self.system_grp.iris_depth_min)

        # Max
        iris_depth_max_add = self._create_node('addDoubleLinear',
                                               'iris_depth_max')
        iris_depth_max_mult = self._create_node('multDoubleLinear',
                                                'iris_depth_max')
        pm.connectAttr(self.system_grp.eyeball_tip, iris_depth_max_add.input1)

        iris_depth_max_mult.input1.set(.5)
        pm.connectAttr(self.system_grp.real_eyeball_radius,
                       iris_depth_max_mult.input2)
        pm.connectAttr(iris_depth_max_mult.output, iris_depth_max_add.input2)
        pm.connectAttr(iris_depth_max_add.output,
                       self.system_grp.iris_depth_max)

    def _create_iris_system_outer_loft_build_curve(self):
        """Create iris outer curve so that a loft can be applied on it."""
        crv, node = pm.duplicateCurve(
            self.eyeball_revolve_surf.u[0.0], ch=True, rn=0, local=0,
            n=self._get_name(
                MayaShapes.NURBS_CURVE, 'iris_system_outer_loft_build'))
        self.iris_system_outer_loft_build_crv = pm.PyNode(crv)
        self.iris_system_outer_loft_build_crv_node = pm.PyNode(node)

        self.iris_system_outer_loft_build_crv_node.relativeValue.set(True)
        pm.parent(
            self.iris_system_outer_loft_build_crv, self.loft_build_crv_grp)

    def _create_iris_inner_loft_build_curve(self):
        """
        Has to be called AFTER Pupil creation since it depends on it.
        Create iris inner curve so that a loft can be applyied on it.
        """
        crv, node = pm.duplicateCurve(
            self.pupil_revolve_surf.u[0.0], ch=True, rn=0, local=0,
            n=self._get_name(
                MayaShapes.NURBS_CURVE, 'iris_inner_loft_build'))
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
        loft_nodes = pm.loft(
            [
                self.iris_system_outer_loft_build_crv,
                self.iris_inner_loft_build_crv
            ],
            d=1, ch=True, n=self._get_name(
                MayaShapes.NURBS_SURFACE, 'iris_lofted'))
        self.iris_system_lofted_surf = loft_nodes[0]
        self.iris_system_lofted_surf_node = loft_nodes[1]
        pm.parent(self.iris_system_lofted_surf, self.lofted_surf_grp)

    def _create_iris_outer_loft_build_curve(self):
        """Create iris outer curve so that a loft can be applyied on it."""
        crv, node = pm.duplicateCurve(
            self.iris_system_lofted_surf.u[0.0], ch=True, rn=0, local=0,
            n=self._get_name(MayaShapes.NURBS_CURVE, 'iris_outer_loft_build'))
        self.iris_outer_loft_build_crv = pm.PyNode(crv)
        self.iris_outer_loft_build_crv_node = pm.PyNode(node)

        # self.iris_inner_loft_build_crv.rotateX.set(180)
        self.iris_outer_loft_build_crv_node.relativeValue.set(True)
        pm.parent(self.iris_outer_loft_build_crv, self.loft_build_crv_grp)

    def _create_lofted_surface(self):
        """Create lofted surface that will then be converted to polygon mesh"""
        loft_nodes = pm.loft(
            (self.iris_outer_loft_build_crv, self.iris_inner_loft_build_crv),
            d=1, ch=True, n=self._get_name(
                MayaShapes.NURBS_SURFACE, 'iris_lofted'))
        self.iris_lofted_surf = loft_nodes[0]
        self.iris_lofted_surf_node = loft_nodes[1]
        pm.parent(self.iris_lofted_surf, self.lofted_surf_grp)

    def _create_system_msh(self):
        self.system_msh = convert_geometries.convert_nurbs_to_poly(
            self.iris_lofted_surf,
            name=self._get_name(MayaShapes.MESH, '{}_system'.format(self.name)))
        pm.parent(self.system_msh, self.system_msh_grp)

    def _unfold_uvs(self):
        pm.polyProjection(
            self.system_msh.faces, ch=False, type='Planar', ibd=True,
            md=self.aim_vector_name)

    def _finish_connect_control_attributes(self):
        """
        Clone the PymelLimb attributes that modifies the iris and connected the
        resulting system_attr into the appropriate graph nodes
        """
        iris_outer_depth_system_grp_attr = self._add_clone_attrs(
            self.iris_outer_depth_pymel_limb_attr)
        iris_radius_offset_system_grp_attr = self._add_clone_attrs(
            self.iris_radius_offset_pymel_limb_attr)
        iris_height_system_grp_attr = self._add_clone_attrs(
            self.iris_height_pymel_limb_attr, operation='*')
        iris_width_system_grp_attr = self._add_clone_attrs(
            self.iris_width_pymel_limb_attr, operation='*')

        set_range = self._create_node('setRange', 'iris_outer')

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
            n=self._get_name(MayaShapes.NURBS_CURVE, 'iris_fade'))
        iris_fade_crv = pm.PyNode(iris_fade_crv)
        self.iris_fade_crv_node = pm.PyNode(self.iris_fade_crv_node)
        self.iris_fade_crv_node.relativeValue.set(True)
        # self.iris_fade_crv_node.isoparmValue.set(0.5)
        # self.eyeball_loft_build_crvs.append(iris_fade_crv)
        self.connect_multi_element(iris_fade_crv,'eyeball_loft_build_crvs')

        pm.parent(iris_fade_crv, self.loft_build_crv_grp)

    def _connect_iris_fade_attribute(self):
        iris_fade_system_grp_attr = self._add_clone_attrs(self.model.iris_fade)
        iris_fade_mdl = self._create_node('multDoubleLinear', 'iris_fade')
        pm.connectAttr(self.system_grp.iris_fade, iris_fade_mdl.input1)
        iris_fade_mdl.input2.set(0.1)
        pm.connectAttr(iris_fade_mdl.output,
                       self.iris_fade_crv_node.isoparmValue)

    def _create_part_anim(self):
        self.anim, self.anim_node = pm.circle(normal=self.aim_vector,
                                              n=self._get_name('controller',
                                                               self.name))
        pm.parent(self.anim, self.aim_anim, relative=True)
        pm.connectAttr(self.system_grp.eyeball_aperture,
                       self.anim_node.radius)
        self.anim.t.set(lock=True)
        self.anim.r.set(lock=True)
        self.anim.sy.set(lock=True)

        settings = (('width', self.anim.scaleX,
                     self.anim_offset_grp.iris_width),
                    ('height', self.anim.scaleZ,
                     self.anim_offset_grp.iris_height))
        for label, anim_attr, offset_grp_attr in settings:
            pm.connectAttr(anim_attr, offset_grp_attr)

        pm.transformLimits(self.anim, enableScaleX=(True, True), sx=(0, 1),
                           enableScaleZ=(True, True), sz=(0, 1))

        iris_radius_attr = add_attr(self.anim, 'double', 'radius')
        iris_radius_offset_attr = add_attr(self.anim, 'double', 'radius_offset')
        iris_inner_depth_attr = add_attr(self.anim, 'double', 'inner_depth')
        iris_outer_depth_attr = add_attr(self.anim, 'double', 'outer_depth')
        iris_fade_attr = add_attr(self.anim, 'double', 'fade')

        pm.connectAttr(iris_radius_attr, self.anim_offset_grp.iris_radius)
        pm.connectAttr(iris_radius_offset_attr,
                       self.anim_offset_grp.iris_radius_offset)
        pm.connectAttr(iris_inner_depth_attr,
                       self.anim_offset_grp.iris_inner_depth)
        pm.connectAttr(iris_outer_depth_attr,
                       self.anim_offset_grp.iris_outer_depth)
        pm.connectAttr(iris_fade_attr, self.anim_offset_grp.iris_fade)

    #  __        __          __            ___ ___       __   __   __
    # |__) |  | |__) |    | /  `     |\/| |__   |  |__| /  \ |  \ /__`
    # |    \__/ |__) |___ | \__,     |  | |___  |  |  | \__/ |__/ .__/
    def create_msh(self):
        self._connect_control_attributes()
        self._create_system_attributes()
        self._connect_system_attributes()
        self._create_iris_system_outer_loft_build_curve()

    def finish_creation(self):
        self._create_iris_inner_loft_build_curve()
        self._create_system_lofted_surface()
        self._create_iris_outer_loft_build_curve()
        self._create_lofted_surface()
        self._create_system_msh()
        self._unfold_uvs()
        self._finish_connect_control_attributes()
        self._create_iris_fade_curve()
        self._connect_iris_fade_attribute()

        self.global_builder.finish_eyeball_creation()

        self._create_render_msh()
        self._assign_shader()

    def delete_mod(self):
        pm.delete(self.msh)
