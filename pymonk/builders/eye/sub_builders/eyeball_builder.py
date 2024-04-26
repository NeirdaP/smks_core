from smks_core.logging import LOGGER
import pymel.core as pm

from smks_core.pymonk.limbs.maya_limbs.pymel_limbs.typed_attributes \
    import (BoolAttr, SeparatorAttr, DoubleAttr, )
from smks_core.maya import convert_geometries, scene
from smks_core.pymonk.builders.eye.sub_builders._eye_parts_builder import (
    _EyePartsBuilder)
from smks_core.pymonk.limbs.maya_limbs.pymel_limbs.pymel_limb_properties import item_limb_property
from smks_core.maya.attributes.add import add_attr
from smks_core.exceptions import AttributeNameError
from smks_core.maya.shapes import MayaShapes

class EyeballBuilder(_EyePartsBuilder):
    _name = 'eyeball'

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
    def create_control_attributes(self):
        """
        Create Eyeball control attributes on PymelLimb
        """
        raise DeprecationWarning(
            'Please use EyeEyeballLimbInit.create_control_attributes() '
            'method from now on.')
        # self.add_attribute(SeparatorAttr(f'{self._name}_controls'))
        # default_eyeball_ratio_model_attr = DoubleAttr(
        #     f'{self._name}_ratio', min_value=0.01, max_value=1.0,
        #     dv=self.default_eyeball_ratio)
        # self.add_attribute(default_eyeball_ratio_model_attr)

    def _create_build_curves(self):
        # create circle arc curve
        circle_nodes = pm.circle(
            sw=180, normal=self.up_vector,
            n=self._get_name(MayaShapes.NURBS_CURVE, '{}_revolve'.format(
                self.name)))
        self.eyeball_revolve_crv = circle_nodes[0]
        self.eyeball_revolve_crv_node = circle_nodes[1]

        # Apply 90 degrees rotation on Y to get the correct portion of the arc
        # for the eyeball revolve
        # self.eyeball_revolve_crv.rotate.set(90, 90, 0)

        pm.parent(self.eyeball_revolve_crv, self.revolve_build_crv_grp)
        LOGGER.debug('self.eyeball_revolve_crv: {self.eyeball_revolve_crv}')

    def _create_nurbs_geometry(self):
        # generate nurbs geometry
        LOGGER.debug(f'self.aim_vector : {self.aim_vector}')
        LOGGER.debug(f'self.default_eyeball_sections : '
                     f'{self.default_eyeball_sections}')
        revolve_nodes = pm.revolve(
            self.eyeball_revolve_crv, axis=self.aim_vector,
            sections=self.default_eyeball_sections,
            n=self._get_name(MayaShapes.NURBS_SURFACE, self.name))
        self.eyeball_revolve_surf = revolve_nodes[0]
        self.eyeball_revolve_surf_node = revolve_nodes[1]

        pm.parent(self.eyeball_revolve_surf, self.revolved_surf_grp)

    def _create_loft_build_curves(self):
        _eyeball_loft_build_crvs = []
        for u in range(21):
            crv, node = pm.duplicateCurve(
                self.eyeball_revolve_surf.u[float(u) / 20],
                ch=True,
                rn=0,
                local=0,
                n=self._get_name(MayaShapes.NURBS_CURVE,
                                 f'eyeball_loft{u + 1}'))
            crv = pm.PyNode(crv)
            node = pm.PyNode(node)
            pm.parent(crv, self.loft_build_crv_grp)
            pm.setAttr(f'{node}.relativeValue', True)
            self.connect_multi_element(crv, 'eyeball_loft_build_crvs')

    def _create_system_attributes(self):
        """
        Add the 3 following attributes to self.system_grp:
            - eyeball_radius
            - eyeball_aperture
            - eyeball_tip on system_grp
        """
        for base_name in (f'real_{self.name}_radius',
                          f'{self.name}_aperture',
                          f'{self.name}_tip'):
            add_attr(self.system_grp, 'double', base_name)

    def _connect_system_attributes(self):
        try:
            system_grp_eye_radius_attr = self._add_clone_attrs(
                self.eye_radius_attr)
        except AttributeNameError as e:
            LOGGER.warning(str(e))
        system_grp_eyeball_ratio_attr = self._add_clone_attrs(
            self.model.eyeball_ratio)

        # Eyeball Radius Attribute
        real_eyeball_radius_mdl = self._create_node('multDoubleLinear',
                                                    'real_eyeball_radius')
        pm.connectAttr(self.system_grp.eye_radius,
                       real_eyeball_radius_mdl.input1)
        pm.connectAttr(self.system_grp.eyeball_ratio,
                       real_eyeball_radius_mdl.input2)
        pm.connectAttr(real_eyeball_radius_mdl.output,
                       self.system_grp.real_eyeball_radius)

        # Output
        pm.connectAttr(self.system_grp.real_eyeball_radius,
                       self.eyeball_revolve_crv_node.radius)
        self.eyeball_revolve_crv_info = self._create_node('curveInfo',
                                                          'eyeball_revolve_crv')
        pm.connectAttr(self.eyeball_revolve_crv.getShape().worldSpace[0],
                       self.eyeball_revolve_crv_info.inputCurve)
        LOGGER.debug(f'self.aim_vector_name: {self.aim_vector_name}')
        LOGGER.debug(f'self.abs_aim_vector_name: {self.abs_aim_vector_name}')
        pm.connectAttr(f'{self.eyeball_revolve_crv_info}.controlPoints[10].'
                       f'{self.abs_aim_vector_name}Value',
                       self.system_grp.eyeball_tip)

        pm.connectAttr(f'{self.eyeball_revolve_crv_info}.controlPoints[10].'
                       f'{self.width_axis_name}Value',
                       self.system_grp.eyeball_aperture)

    def _create_lofted_surface(self):
        loft_nodes = pm.loft(self.eyeball_loft_build_crvs, d=1, ch=True,
                             n=self._get_name(MayaShapes.NURBS_SURFACE,
                                              'eyeball_lofted'))
        self.eyeball_lofted_surf = loft_nodes[0]
        self.eyeball_surf_node = loft_nodes[1]

        if not self.lofted_surf_grp:
            raise RuntimeError(f'self.lofted_surf_grp not found ('
                               f'{self.lofted_surf_grp})')
        pm.parent(self.eyeball_lofted_surf, self.lofted_surf_grp)

    def _create_system_msh(self):
        # generate poly geometry
        self.system_msh = convert_geometries.convert_nurbs_to_poly(
            self.eyeball_lofted_surf,
            name=self._get_name(MayaShapes.MESH, f'{self.name}_system'))
        pm.parent(self.system_msh, self.system_msh_grp)
        LOGGER.debug(f'self.system_msh: {self.system_msh} '
                     f'({repr(self.system_msh)})')

    def _create_transparency_ramp(self):
        """
        Create a radial transparency ramp to simulate the eyeball fading over
        the iris.
        """
        self.eyeball_ramp = self._create_node('ramp', self.name)
        pm.setAttr(f'{self.eyeball_ramp}.type', 4)
        self.eyeball_ramp.interpolation.set(4)
        self.eyeball_ramp.colorEntryList[0].position.set(0.242)
        self.eyeball_ramp.colorEntryList[1].position.set(0.2)
        self.eyeball_ramp.colorEntryList[0].color.set([0, 0, 0])
        self.eyeball_ramp.colorEntryList[1].color.set([1, 1, 1])

        self.eyeball_p2t = self._create_node('place2dTexture', self.name)
        self.eyeball_p2t.coverageU.set(0.5)
        self.eyeball_p2t.coverageV.set(0.5)
        self.eyeball_p2t.translateFrameU.set(0.462)
        self.eyeball_p2t.translateFrameV.set(0.445)

        pm.connectAttr(self.eyeball_p2t.outUV, self.eyeball_ramp.uv)
        pm.connectAttr(self.eyeball_p2t.outUvFilterSize,
                       self.eyeball_ramp.uvFilterSize)

    def _create_offset_ramps(self):
        """
        Create 2 ramps (one for U and on for V) to fill with opaque black color
        the rest of the UDIM that is not covered by the radial transparency
        ramp
        """
        ramps = []
        for i, (channel, values) in enumerate((('v', [0.445, 0.934]),
                                               ('u', [0.462, 0.967066]))):
            ramp = self._create_node('ramp', f'{self.name}_{channel}_offset')
            ramp.interpolation.set(0)
            pm.setAttr(f'{ramp}.type', i)
            values.insert(0, 0.0)
            for i, val in enumerate(values):
                ramp.colorEntryList[i].position.set(val)
                color = [1, 1, 1] if i == 1 else [0, 0, 0]
                ramp.colorEntryList[i].color.set(color)
            ramps.append(ramp)
        self.v_offset_ramp, self.u_offset_ramp = ramps
        for a, b in ([self.eyeball_ramp, self.v_offset_ramp], ramps):
            pm.connectAttr(a.outColor, b.colorEntryList[1].color)

    def _connect_ramps_to_shader(self):
        LOGGER.debug(f'self.shader ({type(self.shader)}): {self.shader}')
        pm.connectAttr(self.u_offset_ramp.outColor, self.shader.transparency)

    def _unfold_uvs(self):
        LOGGER.debug(f'self.abs_aim_vector_name: {self.abs_aim_vector_name}')
        pm.polyProjection(self.system_msh.faces, ch=False, type='Planar',
                          ibd=True, md=self.abs_aim_vector_name)
        pm.polyMapCut(self.system_msh.e[369], self.system_msh.e[371],
                      self.system_msh.e[373], self.system_msh.e[375],
                      self.system_msh.e[377], self.system_msh.e[379],
                      self.system_msh.e[381], self.system_msh.e[383],
                      self.system_msh.e[389], self.system_msh.e[391],
                      self.system_msh.e[393], self.system_msh.e[395],
                      self.system_msh.e[397], self.system_msh.e[399],
                      ch=True)
        pm.polyEditUV(self.system_msh.map[0:191], self.system_msh.map[352:364],
                      u=0, v=-1.0)

        # l: 192:351 front
        # l: 0:191 + 352:367 back

        # Unfold
        scene.load_plugin('Unfold3D')
        shells = [[self.system_msh.map[192:351], ],
                  [self.system_msh.map[0:191], self.system_msh.map[352:364]]]
        shell = shells[1] if sum(self.aim_vector) > 0 else shells[0]
        pm.polyFlipUV(shell, flipType=0, local=True, usePivot=True, pivotU=0.5,
                      pivotV=-0.5, cutUV=1)

        # raise RuntimeError('stop')
        for shell in shells:
            pm.self.default_eyeball_ratiou3dOptimize(shell, iterations=8, power=1, surfangle=1,
                           borderintersection=False, triangleflip=True,
                           mapsize=1024, roomspace=0)

        pm.polyEditUV(shells[1], u=-0.738093, v=0.32150171)
        pm.polyNormalizeUV(self.system_msh.map[0:364], normalizeType=1,
                           preserveAspectRatio=True, centerOnTile=True,
                           normalizeDirection=0)

    def _create_part_anim(self):
        self.anim, self.anim_node = pm.circle(normal=self.aim_vector,
                                              n=self._get_name('controller',
                                                               self.name))
        pm.parent(self.anim, self.aim_anim, relative=True)
        pm.connectAttr(self.system_grp.real_eyeball_radius,
                       self.anim_node.radius)
        self.anim.t.set(lock=True)
        self.anim.r.set(lock=True)

        eyeball_ratio_offset_attr = add_attr(self.anim, 'double', 'radius')
        pm.connectAttr(eyeball_ratio_offset_attr,
                       self.anim_offset_grp.eyeball_ratio)

    #  __        __          __            ___ ___       __   __   __
    # |__) |  | |__) |    | /  `     |\/| |__   |  |__| /  \ |  \ /__`
    # |    \__/ |__) |___ | \__,     |  | |___  |  |  | \__/ |__/ .__/
    def create_msh(self):
        self._create_build_curves()
        self._create_nurbs_geometry()
        self._create_loft_build_curves()
        self._create_system_attributes()
        self._connect_system_attributes()

    def finish_creation(self):
        self._create_lofted_surface()
        self._create_system_msh()
        self._unfold_uvs()

        self._create_render_msh()
        if self._assign_shader():
            self._create_transparency_ramp()
            self._create_offset_ramps()
            self._connect_ramps_to_shader()

    def delete_mod(self):
        pm.delete(self.msh)