import pymel.core as pm

from smks_core.src.maya.nodes.attributes.add import add_attr
from smks_core.src.maya.nodes.attributes.enums import MayaAttributeType
from smks_core.src.maya.nodes.dg.enums import MayaDgType
from smks_core.src.maya.nodes.dag.shapes.enums import MayaShapeType
from smks_core.src.pymonk.core.maya.builders.eye.eye_part_mixin import PupilMixin
from smks_core.src.pymonk.core.maya.builders.mod_builders._eye_part_mod_builder import _EyePartModBuilder
from smks_core.src.pymonk.core.maya.limbs.attributes.eye_limb_attributes import EyeLimbAttribute
from smks_core.src.python.maths.scalars.operations.enums import Operation


class PupilModBuilder(PupilMixin, _EyePartModBuilder):
    def __init__(self, limb):
        super().__init__(limb)
        self.allowed_elements.add(EyeLimbAttribute.PUPIL_SYSTEM_MSH)

    @property
    def surf(self):
        return self.pupil_revolve_surf

    @property
    def iris_inner_depth_attr(self):
        return self.limb.iris_inner_depth_attr

    def _create_build_curves(self):
        circle_nodes = pm.circle(sw=90, normal=self.up_vector,
                                 n=self.get_name(MayaShapeType.NURBS_CURVE))
        self.pupil_revolve_crv = circle_nodes[0]
        self.pupil_revolve_crv_node = circle_nodes[1]
        self.pupil_revolve_crv.rotate.set(0, 0, 180)
        pm.parent(self.pupil_revolve_crv, self.revolve_build_crv_grp)

    def _create_revolve_surface(self):
        """Create nurbs geometry"""
        revolve_nodes = pm.revolve(self.pupil_revolve_crv,
                                   axis=self.aim_vector,
                                   sections=self.default_eyeball_sections,
                                   n=self.get_name(MayaShapeType.NURBS_SURFACE))
        pupil_revolve_surf = revolve_nodes[0]
        self.connect_single(pupil_revolve_surf,
                            EyeLimbAttribute.PUPIL_REVOLVE_SURF)
        pupil_revolve_surf_node = revolve_nodes[1]

        # Reverse Surface
        reverse_surf = self._create_node(MayaDgType.REVERSE_SURFACE)
        pupil_revolve_surf_node.outputSurface.connect(
                reverse_surf.inputSurface)
        surf_shape = self.pupil_revolve_surf.getShape()
        reverse_surf.outputSurface.connect(surf_shape.create, force=True)

        pm.parent(self.pupil_revolve_surf, self.revolved_surf_grp)

    def _create_system_attributes(self):
        real_pupil_radius_system_grp_attr = add_attr(
                self.limb_system_grp, MayaAttributeType.DOUBLE,
                EyeLimbAttribute.REAL_PUPIL_RADIUS)

    def _connect_pupil_attributes(self):
        """Connect pupil control attributes."""

        model = self.limb.model

        iris_inner_depth_system_grp_attr = self._add_clone_attrs(
            EyeLimbAttribute.IRIS_INNER_DEPTH)
        pupil_radius_system_grp_attr = self._add_clone_attrs(
                EyeLimbAttribute.PUPIL_RADIUS)
        pupil_depth_system_grp_attr = self._add_clone_attrs(
                EyeLimbAttribute.PUPIL_DEPTH)
        pupil_height_system_grp_attr = self._add_clone_attrs(
            EyeLimbAttribute.PUPIL_HEIGHT, operation=Operation.MULT)
        pupil_width_system_grp_attr = self._add_clone_attrs(
                EyeLimbAttribute.PUPIL_WIDTH, operation=Operation.MULT)

        # Revolve Curve Set Range
        pupil_revolve_crv_set_range = self._create_node(MayaDgType.SET_RANGE,
                                                        'revolve_crv')

        # negate_mdl = self._create_node(
        #     'pupil_revolve_crv_negate', node_type='multDoubleLinear')
        # negate_mdl.input2.set(-1)

        # Iris Depth (X Channel)
        # new_min = 10 if self.reverse else -10
        self.limb_system_grp.iris_inner_depth.connect(
                pupil_revolve_crv_set_range.valueX)
        pupil_revolve_crv_set_range.oldMinX.set(-10)
        pupil_revolve_crv_set_range.oldMaxX.set(10)

        # reverse = sum(self.aim_vector) < 0
        reverse = False
        if reverse:
            self.limb_system_grp.iris_depth_max.connect(
                    pupil_revolve_crv_set_range.minX)
            self.limb_system_grp.iris_depth_min.connect(
                    pupil_revolve_crv_set_range.maxX)
        else:
            self.limb_system_grp.iris_depth_min.connect(
                    pupil_revolve_crv_set_range.minX)
            self.limb_system_grp.iris_depth_max.connect(
                    pupil_revolve_crv_set_range.maxX)

        pupil_revolve_crv_set_range.outValueX.connect(
                f'{self.pupil_revolve_crv}.t{self.abs_aim_vector_name}')

        # Pupil Radius (Y channel)
        self.limb_system_grp.pupil_radius.connect(
                pupil_revolve_crv_set_range.valueY)
        pupil_revolve_crv_set_range.oldMinY.set(0.0)
        pupil_revolve_crv_set_range.oldMaxY.set(10)
        pupil_revolve_crv_set_range.minY.set(0.0)
        self.limb_system_grp.eyeball_aperture.connect(
                pupil_revolve_crv_set_range.maxY)
        pupil_revolve_crv_set_range.outValueY.connect(
                self.limb_system_grp.real_pupil_radius)
        self.limb_system_grp.real_pupil_radius.connect(
                self.pupil_revolve_crv_node.radius)

        # Pupil Depth (Z channel)
        self.limb_system_grp.pupil_depth.connect(
                pupil_revolve_crv_set_range.valueZ)
        pupil_revolve_crv_set_range.oldMinZ.set(-10)
        pupil_revolve_crv_set_range.oldMaxZ.set(10)
        pupil_revolve_crv_set_range.minZ.set(-1)
        pupil_revolve_crv_set_range.maxZ.set(1)
        pupil_revolve_crv_set_range.outValueZ.connect(
                self.pupil_revolve_crv.scaleY)

        # Revolve Surf Set Range
        pupil_revolve_surf_set_range = self._create_node(
            MayaDgType.SET_RANGE, 'revolve_surf')

        # Pupil Height (Z channel)
        self.limb_system_grp.pupil_height.connect(
                pupil_revolve_surf_set_range.valueZ)
        pupil_revolve_surf_set_range.oldMinZ.set(0)
        pupil_revolve_surf_set_range.oldMaxZ.set(10)
        pupil_revolve_surf_set_range.minZ.set(0.0)
        pupil_revolve_surf_set_range.maxZ.set(1.0)
        pupil_revolve_surf_set_range.outValueZ.connect(
                self.pupil_revolve_surf.scaleZ)

        # Pupil Width (X channel)
        self.limb_system_grp.pupil_width.connect(
                pupil_revolve_surf_set_range.valueX)
        pupil_revolve_surf_set_range.oldMinX.set(0)
        pupil_revolve_surf_set_range.oldMaxX.set(10)
        pupil_revolve_surf_set_range.minX.set(0.0)
        pupil_revolve_surf_set_range.maxX.set(1.0)
        pupil_revolve_surf_set_range.outValueX.connect(
                self.pupil_revolve_surf.scaleX)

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
