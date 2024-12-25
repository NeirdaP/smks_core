import pymel.core as pm
from pymel.core.nodetypes import Transform

from smks_core.maya.nodes.attributes.add import add_attr
from smks_core.maya.convert_geometries import convert_nurbs_to_poly
from smks_core.maya.nodes.attributes.enums import MayaAttributeType
from smks_core.maya.nodes.enums import MayaNodeType
from smks_core.maya.nodes.shapes.enums import MayaShape
from smks_core.pymonk.maya.builders.mod_builders._abstract_eye_mod_builder\
    import _AbstractEyeModBuilder
from smks_core.pymonk.maya.limb_attributes import LimbAttribute
from smks_core.python.math_enums import Operation


class EyePupilModBuilder(_AbstractEyeModBuilder):
    def __init__(self, limb):
        super().__init__(limb)
        self.allowed_elements.add(LimbAttribute.PUPIL_SYSTEM_MSH)

    @property
    def eye_part(self):
        return 'pupil'

    @property
    def system_msh(self):
        return self.limb.get_single(LimbAttribute.PUPIL_SYSTEM_MSH)

    @property
    def msh(self):
        return self.limb.get_single(LimbAttribute.PUPIL_MSH)

    @msh.setter
    def msh(self, msh: Transform):
        self.connect_single(msh, LimbAttribute.PUPIL_MSH)

    @property
    def iris_inner_depth_attr(self):
        return self.limb.iris_inner_depth_attr

    def _create_build_curves(self):
        circle_nodes = pm.circle(sw=90, normal=self.up_vector,
                                 n=self.get_name(MayaShape.NURBS_CURVE))
        self.pupil_revolve_crv = circle_nodes[0]
        self.pupil_revolve_crv_node = circle_nodes[1]
        self.pupil_revolve_crv.rotate.set(0, 0, 180)
        pm.parent(self.pupil_revolve_crv, self.revolve_build_crv_grp)

    def _create_revolve_surface(self):
        """Create nurbs geometry"""
        revolve_nodes = pm.revolve(self.pupil_revolve_crv,
                                   axis=self.aim_vector,
                                   sections=self.default_eyeball_sections,
                                   n=self.get_name(MayaShape.NURBS_SURFACE))
        pupil_revolve_surf = revolve_nodes[0]
        self.connect_single(pupil_revolve_surf,
                            LimbAttribute.PUPIL_REVOLVE_SURF)
        pupil_revolve_surf_node = revolve_nodes[1]

        # Reverse Surface
        reverse_surf = self._create_node(MayaNodeType.REVERSE_SURFACE)
        pupil_revolve_surf_node.outputSurface.connect(
                reverse_surf.inputSurface)
        surf_shape = self.pupil_revolve_surf.getShape()
        reverse_surf.outputSurface.connect(surf_shape.create, force=True)

        pm.parent(self.pupil_revolve_surf, self.revolved_surf_grp)

    def _create_system_attributes(self):
        real_pupil_radius_system_grp_attr = add_attr(
                self.system_grp, MayaAttributeType.DOUBLE,
                LimbAttribute.REAL_PUPIL_RADIUS)

    def _connect_pupil_attributes(self):
        """Connect pupil control attributes."""

        model = self.limb.model

        iris_inner_depth_system_grp_attr = self._add_clone_attrs(
            LimbAttribute.IRIS_INNER_DEPTH)
        pupil_radius_system_grp_attr = self._add_clone_attrs(
                LimbAttribute.PUPIL_RADIUS)
        pupil_depth_system_grp_attr = self._add_clone_attrs(
                LimbAttribute.PUPIL_DEPTH)
        pupil_height_system_grp_attr = self._add_clone_attrs(
            LimbAttribute.PUPIL_HEIGHT, operation=Operation.MULT, factor=.1)
        pupil_width_system_grp_attr = self._add_clone_attrs(
                LimbAttribute.PUPIL_WIDTH, operation=Operation.MULT, factor=.1)

        # Revolve Curve Set Range
        pupil_revolve_crv_set_range = self._create_node(MayaNodeType.SET_RANGE,
                                                        'revolve_crv')

        # negate_mdl = self._create_node(
        #     'pupil_revolve_crv_negate', node_type='multDoubleLinear')
        # negate_mdl.input2.set(-1)

        # Iris Depth (X Channel)
        # new_min = 10 if self.reverse else -10
        self.system_grp.iris_inner_depth.connect(
                pupil_revolve_crv_set_range.valueX)
        pupil_revolve_crv_set_range.oldMinX.set(-10)
        pupil_revolve_crv_set_range.oldMaxX.set(10)

        # reverse = sum(self.aim_vector) < 0
        reverse = False
        if reverse:
            self.system_grp.iris_depth_max.connect(
                    pupil_revolve_crv_set_range.minX)
            self.system_grp.iris_depth_min.connect(
                    pupil_revolve_crv_set_range.maxX)
        else:
            self.system_grp.iris_depth_min.connect(
                    pupil_revolve_crv_set_range.minX)
            self.system_grp.iris_depth_max.connect(
                    pupil_revolve_crv_set_range.maxX)

        pupil_revolve_crv_set_range.outValueX.connect(
                f'{self.pupil_revolve_crv}.t{self.abs_aim_vector_name}')

        # Pupil Radius (Y channel)
        self.system_grp.pupil_radius.connect(
                pupil_revolve_crv_set_range.valueY)
        pupil_revolve_crv_set_range.oldMinY.set(0.0)
        pupil_revolve_crv_set_range.oldMaxY.set(10)
        pupil_revolve_crv_set_range.minY.set(0.0)
        self.system_grp.eyeball_aperture.connect(
                pupil_revolve_crv_set_range.maxY)
        pupil_revolve_crv_set_range.outValueY.connect(
                self.system_grp.real_pupil_radius)
        self.system_grp.real_pupil_radius.connect(
                self.pupil_revolve_crv_node.radius)

        # Pupil Depth (Z channel)
        self.system_grp.pupil_depth.connect(pupil_revolve_crv_set_range.valueZ)
        pupil_revolve_crv_set_range.oldMinZ.set(-10)
        pupil_revolve_crv_set_range.oldMaxZ.set(10)
        pupil_revolve_crv_set_range.minZ.set(-1)
        pupil_revolve_crv_set_range.maxZ.set(1)
        pupil_revolve_crv_set_range.outValueZ.connect(
                self.pupil_revolve_crv.scaleY)

        # Revolve Surf Set Range
        pupil_revolve_surf_set_range = self._create_node(
            MayaNodeType.SET_RANGE, 'revolve_surf')

        # Pupil Height (Z channel)
        self.system_grp.pupil_height.connect(
                pupil_revolve_surf_set_range.valueZ)
        pupil_revolve_surf_set_range.oldMinZ.set(0)
        pupil_revolve_surf_set_range.oldMaxZ.set(10)
        pupil_revolve_surf_set_range.minZ.set(0.0)
        pupil_revolve_surf_set_range.maxZ.set(1.0)
        pupil_revolve_surf_set_range.outValueZ.connect(
                self.pupil_revolve_surf.scaleZ)

        # Pupil Width (X channel)
        self.system_grp.pupil_width.connect(
                pupil_revolve_surf_set_range.valueX)
        pupil_revolve_surf_set_range.oldMinX.set(0)
        pupil_revolve_surf_set_range.oldMaxX.set(10)
        pupil_revolve_surf_set_range.minX.set(0.0)
        pupil_revolve_surf_set_range.maxX.set(1.0)
        pupil_revolve_surf_set_range.outValueX.connect(
                self.pupil_revolve_surf.scaleX)

    def _create_system_msh(self):
        """Create polygon mesh geometry."""
        name = self.get_name(MayaShape.MESH, 'system')
        pupil_system_msh = convert_nurbs_to_poly(self.pupil_revolve_surf,
                                                 name=name)
        self.connect_single(pupil_system_msh, LimbAttribute.PUPIL_SYSTEM_MSH)
        pm.parent(self.system_msh, self.system_msh_grp)

    def _unfold_uvs(self):
        pm.polyProjection(self.system_msh.faces, ch=False, type='Planar',
                          ibd=True, md=self.aim_vector_name)

    def build(self):
        # self.naming.core_name = f'{self.unique_label}_{self.eye_part}'
        self._create_build_curves()
        self._create_revolve_surface()
        self._create_system_attributes()
        self._connect_pupil_attributes()
        self._create_system_msh()
        self._unfold_uvs()
        self._create_render_msh()
        self._assign_shader()
        # self.global_builder.finish_iris_creation()
