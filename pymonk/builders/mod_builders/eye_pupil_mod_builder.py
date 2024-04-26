import pymel.core as pm

from smks_core.maya.attributes.add import add_attr
from smks_core.maya.convert_geometries import convert_nurbs_to_poly
from smks_core.maya.shapes import MayaShapes
from smks_core.pymonk.builders.mod_builders._base_mod_builder import (
    _BaseModBuilder)


class EyePupilModBuilder(_BaseModBuilder):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    def _create_build_curves(self):
        circle_nodes = pm.circle(sw=90, normal=self.up_vector,
                                 n=self._get_name(MayaShapes.NURBS_CURVE,
                                                  self.name))
        self.pupil_revolve_crv = circle_nodes[0]
        self.pupil_revolve_crv_node = circle_nodes[1]
        self.pupil_revolve_crv.rotate.set(0, 0, 180)
        pm.parent(self.pupil_revolve_crv, self.revolve_build_crv_grp)

    def _create_revolve_surface(self):
        """Create nurbs geometry"""
        revolve_nodes = pm.revolve(
            self.pupil_revolve_crv, axis=self.aim_vector,
            sections=self.default_eyeball_sections,
            n=self._get_name(MayaShapes.NURBS_SURFACE, self.name))
        self.pupil_revolve_surf = revolve_nodes[0]
        pupil_revolve_surf_node = revolve_nodes[1]

        # Reverse Surface
        reverse_surf = self._create_node('reverseSurface', self.name)
        pm.connectAttr(pupil_revolve_surf_node.outputSurface,
                       reverse_surf.inputSurface)
        pm.connectAttr(reverse_surf.outputSurface,
                       self.pupil_revolve_surf.getShape().create, force=True)
        pm.parent(self.pupil_revolve_surf, self.revolved_surf_grp)

    def _create_system_attributes(self):
        real_pupil_radius_system_grp_attr = add_attr(self.system_grp, 'double',
                                                     'real_pupil_radius')

    def _connect_pupil_attributes(self):
        """Connect pupil control attributes."""
        iris_inner_depth_system_grp_attr = self._add_clone_attrs(
            self.model.iris_inner_depth)
        pupil_radius_system_grp_attr = self._add_clone_attrs(
            self.model.pupil_radius)
        pupil_depth_system_grp_attr = self._add_clone_attrs(
            self.model.pupil_depth)
        pupil_height_system_grp_attr = self._add_clone_attrs(
            self.model.pupil_height, operation='*')
        pupil_width_system_grp_attr = self._add_clone_attrs(
            self.model.pupil_width, operation='*')

        # Revolve Curve Set Range
        self.pupil_revolve_crv_set_range = self._create_node(
            'setRange', 'pupil_revolve_crv')

        # negate_mdl = self._create_node(
        #     'pupil_revolve_crv_negate', node_type='multDoubleLinear')
        # negate_mdl.input2.set(-1)

        # Iris Depth (X Channel)
        # new_min = 10 if self.reverse else -10
        pm.connectAttr(self.system_grp.iris_inner_depth,
                       self.pupil_revolve_crv_set_range.valueX)
        self.pupil_revolve_crv_set_range.oldMinX.set(-10)
        self.pupil_revolve_crv_set_range.oldMaxX.set(10)

        # reverse = sum(self.aim_vector) < 0
        reverse = False
        pm.connectAttr(self.system_grp.iris_depth_max if reverse
                       else self.system_grp.iris_depth_min,
                       self.pupil_revolve_crv_set_range.minX)
        pm.connectAttr(self.system_grp.iris_depth_min if reverse
                       else self.system_grp.iris_depth_max,
                       self.pupil_revolve_crv_set_range.maxX)

        pm.connectAttr(self.pupil_revolve_crv_set_range.outValueX,
                       f'{self.pupil_revolve_crv}.t{self.abs_aim_vector_name}')

        # Pupil Radius (Y channel)
        pm.connectAttr(self.system_grp.pupil_radius,
                       self.pupil_revolve_crv_set_range.valueY)
        self.pupil_revolve_crv_set_range.oldMinY.set(0.0)
        self.pupil_revolve_crv_set_range.oldMaxY.set(10)
        self.pupil_revolve_crv_set_range.minY.set(0.0)
        pm.connectAttr(self.system_grp.eyeball_aperture,
                       self.pupil_revolve_crv_set_range.maxY)
        pm.connectAttr(self.pupil_revolve_crv_set_range.outValueY,
                       self.system_grp.real_pupil_radius)
        pm.connectAttr(self.system_grp.real_pupil_radius,
                       self.pupil_revolve_crv_node.radius)

        # Pupil Depth (Z channel)
        pm.connectAttr(self.system_grp.pupil_depth,
                       self.pupil_revolve_crv_set_range.valueZ)
        self.pupil_revolve_crv_set_range.oldMinZ.set(-10)
        self.pupil_revolve_crv_set_range.oldMaxZ.set(10)
        self.pupil_revolve_crv_set_range.minZ.set(-1)
        self.pupil_revolve_crv_set_range.maxZ.set(1)
        pm.connectAttr(self.pupil_revolve_crv_set_range.outValueZ,
                       self.pupil_revolve_crv.scaleY)

        # Revolve Surf Set Range
        self.pupil_revolve_surf_set_range = self._create_node(
            'setRange', 'pupil_revolve_surf')

        # Pupil Height (Z channel)
        pm.connectAttr(self.system_grp.pupil_height,
                       self.pupil_revolve_surf_set_range.valueZ)
        self.pupil_revolve_surf_set_range.oldMinZ.set(0)
        self.pupil_revolve_surf_set_range.oldMaxZ.set(10)
        self.pupil_revolve_surf_set_range.minZ.set(0.0)
        self.pupil_revolve_surf_set_range.maxZ.set(1.0)
        pm.connectAttr(self.pupil_revolve_surf_set_range.outValueZ,
                       self.pupil_revolve_surf.scaleZ)

        # Pupil Width (X channel)
        pm.connectAttr(self.system_grp.pupil_width,
                       self.pupil_revolve_surf_set_range.valueX)
        self.pupil_revolve_surf_set_range.oldMinX.set(0)
        self.pupil_revolve_surf_set_range.oldMaxX.set(10)
        self.pupil_revolve_surf_set_range.minX.set(0.0)
        self.pupil_revolve_surf_set_range.maxX.set(1.0)
        pm.connectAttr(self.pupil_revolve_surf_set_range.outValueX,
                       self.pupil_revolve_surf.scaleX)

    def _create_system_msh(self):
        """Create polygon mesh geometry."""
        name = self._get_name(MayaShapes.MESH, f'{self.name}_system')
        self.system_msh = convert_nurbs_to_poly(self.pupil_revolve_surf,
                                                name=name)
        pm.parent(self.system_msh, self.system_msh_grp)

    def _unfold_uvs(self):
        pm.polyProjection(self.system_msh.faces, ch=False, type='Planar',
                          ibd=True, md=self.aim_vector_name)

    def build(self):
        self._create_build_curves()
        self._create_revolve_surface()
        self._create_system_attributes()
        self._connect_pupil_attributes()
        self._create_system_msh()
        self._unfold_uvs()
        self._create_render_msh()
        self._assign_shader()
        self.global_builder.finish_iris_creation()
