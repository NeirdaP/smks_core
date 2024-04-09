import pymel.core as pm

from smks_core.maya.rigging.pymonk.limbs.maya_limbs.pymel_limbs.typed_attributes \
    import (BoolAttr, SeparatorAttr, DoubleAttr, )
from smks_core.utils.maya import convert_geometries
from smks_core.utils.maya.attributes import add_attr

from smks_core.utils.maya.shapes import MayaShapes
from smks_core.maya.rigging.pymonk.builders.eye._eye_parts_builder import (
    _EyePartsBuilder)
from smks_core.maya.rigging.pymonk.limbs.maya_limbs.pymel_limbs.pymel_limb_properties import item_limb_property


class PupilBuilder(_EyePartsBuilder):
    _name = 'pupil'

    #  __   __   __   __   ___  __  ___    ___  __
    # |__) |__) /  \ |__) |__  |__)  |  | |__  /__`
    # |    |  \ \__/ |    |___ |  \  |  | |___ .__/
    # # Local properties
    msh = item_limb_property(BoolAttr(f'{_name}_msh'), None)
    system_msh = item_limb_property(BoolAttr(f'{_name}_system_msh'), None)
    uv_msh = item_limb_property(BoolAttr(f'{_name}_uv_msh'), None)

    #  __   __        __  ___  __        __  ___  __   __
    # /  ` /  \ |\ | /__`  |  |__) |  | /  `  |  /  \ |__)
    # \__, \__/ | \| .__/  |  |  \ \__/ \__,  |  \__/ |  \
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    #  __   __              ___  ___           ___ ___       __   __   __
    # |__) |__) | \  /  /\   |  |__      |\/| |__   |  |__| /  \ |  \ /__`
    # |    |  \ |  \/  /~~\  |  |___     |  | |___  |  |  | \__/ |__/ .__/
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

    def create_control_attributes(self):
        """
        Create pupil control attribute
        """
        self.add_attribute(SeparatorAttr(f'{self._name}_controls'))
        shared_kwargs = {'min_value': 0.0, 'max_value': 10.0}
        settings = (
            ('radius', self.default_pupil_radius),
            ('depth', self.default_pupil_depth),
            ('width', self.default_pupil_width),
            ('height', self.default_pupil_height),
        )
        for label, default_value in settings:
            # self.pymel_limb.add_attr('double', f'{self._name}_{label}',
            #                          dv=default_value, **shared_kwargs)
            model_attr = DoubleAttr(f'{self._name}_{label}', dv=default_value,
                                    **shared_kwargs)
            self.add_attribute(model_attr)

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
        self.system_msh = convert_geometries.convert_nurbs_to_poly(
            self.pupil_revolve_surf, name=self._get_name(MayaShapes.MESH,
                                                         f'{self.name}_system'))
        pm.parent(self.system_msh, self.system_msh_grp)

    def _unfold_uvs(self):
        pm.polyProjection(self.system_msh.faces, ch=False, type='Planar',
                          ibd=True, md=self.aim_vector_name)

    def _create_part_anim(self):
        self.anim, self.anim_node = pm.circle(
            normal=self.aim_vector,
            n=self._get_name('controller', self.name))
        pm.parent(self.anim, self.aim_anim, relative=True)
        pm.connectAttr(self.system_grp.real_pupil_radius, self.anim_node.radius)
        self.anim.t.set(lock=True)
        self.anim.r.set(lock=True)
        self.anim.sy.set(lock=True)

        settings = (('width', self.anim.scaleX,
                     self.anim_offset_grp.pupil_width),
                    ('height', self.anim.scaleZ,
                     self.anim_offset_grp.pupil_height))
        for label, anim_attr, offset_grp_attr in settings:
            # ratio_mdl = self._create_node('multDoubleLinear',
            #                               f'pupil_{label}_ratio')
            # pm.connectAttr(anim_attr, ratio_mdl.input1)
            # ratio_mdl.input2.set(10)
            # pm.connectAttr(ratio_mdl.output, offset_grp_attr)
            pm.connectAttr(anim_attr, offset_grp_attr)

        pm.transformLimits(self.anim, enableScaleX=(True, True), sx=(0, 1),
                           enableScaleZ=(True, True), sz=(0, 1))

        pupil_radius_attr = add_attr(self.anim, 'double', 'radius')
        pupil_depth_attr = add_attr(self.anim, 'double', 'depth')
        pm.connectAttr(pupil_radius_attr, self.anim_offset_grp.pupil_radius)
        pm.connectAttr(pupil_depth_attr, self.anim_offset_grp.pupil_depth)

    #  __        __          __            ___ ___       __   __   __
    # |__) |  | |__) |    | /  `     |\/| |__   |  |__| /  \ |  \ /__`
    # |    \__/ |__) |___ | \__,     |  | |___  |  |  | \__/ |__/ .__/
    def create_msh(self):
        """Create curve"""
        self._create_build_curves()
        self._create_revolve_surface()
        self._create_system_attributes()
        self._connect_pupil_attributes()
        self._create_system_msh()
        self._unfold_uvs()
        self._create_render_msh()
        self._assign_shader()
        self.global_builder.finish_iris_creation()

    def delete_mod(self):
        pm.delete(self.msh)
