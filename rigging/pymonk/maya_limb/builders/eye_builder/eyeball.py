from smks_core.logging import LOGGER
import pymel.core as pm
from smks_core.utils.maya import attributes, convert_geometries, scene
from smks_core.rigging import tools as rig_tools
# from smks_core.utils.python.properties import ctrl_property
from smks_core.rigging.pymonk.maya_limb.builders.eye_builder import _abstract
from smks_core.rigging.pymonk.maya_limb.pymel_limb_properties import \
    item_limb_property


class Eyeball(_abstract.EyeBuilder):
    _name = 'eyeball'
    #  __   __   __   __   ___  __  ___    ___  __
    # |__) |__) /  \ |__) |__  |__)  |  | |__  /__`
    # |    |  \ \__/ |    |___ |  \  |  | |___ .__/
    # # Distant properties
    # default_eyeball_ratio = ctrl_property('default_eyeball_ratio')
    # default_eyeball_sections = ctrl_property('default_eyeball_sections')
    # naming_convention = ctrl_property('naming_convention')
    # eyeball_color = ctrl_property('eyeball_color')
    # primary_axis = ctrl_property('primary_axis')
    # iris_fade_crv = ctrl_property('iris_fade_crv')
    # primary_axis_name = ctrl_property('primary_axis_name')
    # abs_primary_axis_name = ctrl_property('abs_primary_axis_name')
    #
    # # Local properties
    eyeball_revolve_crv = item_limb_property('eyeball_revolve_crv', None)
    eyeball_revolve_crv_node = item_limb_property('eyeball_revolve_crv_node',
                                                  None)

    eyeball_loft_build_crvs = item_limb_property('eyeball_loft_build_crvs',
                                                 None)
    eyeball_revolve_surf = item_limb_property('eyeball_revolve_surf', None)
    msh = item_limb_property('{}_msh'.format(_name), None)
    system_msh = item_limb_property('{}_system_msh'.format(_name), None)
    uv_msh = item_limb_property('{}_uv_msh'.format(_name), None)

    # eyeball_tip_attr = item_limb_property('eyeball_tip_attr', None)
    # eyeball_radius_attr = item_limb_property('eyeball_radius_attr', None)
    # eyeball_aperture_attr = item_limb_property('eyeball_aperture_attr', None)

    # @property
    # def system_msh(self):
    #     return self.eye_builder.eyeball_system_msh
    #
    # @system_msh.setter
    # def system_msh(self, system_msh):
    #     self.eye_builder.eyeball_system_msh = system_msh

    #  __   __        __  ___  __        __  ___  __   __
    # /  ` /  \ |\ | /__`  |  |__) |  | /  `  |  /  \ |__)
    # \__, \__/ | \| .__/  |  |  \ \__/ \__,  |  \__/ |  \
    def __init__(self, eye_builder):
        super(Eyeball, self).__init__(eye_builder)


    system_msh = item_limb_property('system_msh', None)

    #  __   __              ___  ___           ___ ___       __   __   __
    # |__) |__) | \  /  /\   |  |__      |\/| |__   |  |__| /  \ |  \ /__`
    # |    |  \ |  \/  /~~\  |  |___     |  | |___  |  |  | \__/ |__/ .__/
    def _create_control_attributes(self):
        # create control attribute
        attributes.add_attr(self.pymel_limb, 'separator', 'eyeball_controls')
        self.eyeball_ratio_attr = attributes.add_attr(
            self.pymel_limb, 'double',
            'eyeball_ratio',
            min_value=0.01, max_value=1.0,
            dv=self.default_eyeball_ratio)
        self.eyeball_ratio_attr = pm.Attribute(self.eyeball_ratio_attr)

    def _create_build_curves(self):
        # create circle arc curve
        circle_nodes = pm.circle(
            sw=180, normal=self.secondary_axis,
            n=self._get_name('eyeball_revolve', 'nurbsCurve', self.side_name))
        self.eyeball_revolve_crv = circle_nodes[0]
        self.eyeball_revolve_crv_node = circle_nodes[1]

        # Apply 90 degrees rotation on Y to get the correct portion of the arc
        # for the eyeball revolve
        self.eyeball_revolve_crv.rotate.set(0, 90, 0)

        pm.parent(self.eyeball_revolve_crv, self.revolve_build_crv_grp)
        LOGGER.debug('self.eyeball_revolve_crv: {}'.format(
            self.eyeball_revolve_crv))

    def _create_nurbs_geometry(self):
        # generate nurbs geometry
        LOGGER.debug('self.primary_axis : {}'.format(self.primary_axis))
        LOGGER.debug('self.default_eyeball_sections : {}'.format(
            self.default_eyeball_sections))
        revolve_nodes = pm.revolve(
            self.eyeball_revolve_crv, axis=self.primary_axis,
            sections=self.default_eyeball_sections,
            n=self._get_name(self.name, 'nurbsSurface', self.side_name))
        self.eyeball_revolve_surf = revolve_nodes[0]
        self.eyeball_revolve_surf_node = revolve_nodes[1]

        pm.parent(self.eyeball_revolve_surf, self.revolved_surf_grp)

    def _create_loft_build_curves(self):
        _eyeball_loft_build_crvs = []
        # _eyeball_nodes = []
        for u in range(21):
            crv, node = pm.duplicateCurve(
                self.eyeball_revolve_surf.u[float(u) / 20],
                ch=True,
                rn=0,
                local=0,
                n=self._get_name(
                    'eyeball_loft{}'.format(u + 1),
                    'nurbsCurve', self.side_name))
            crv = pm.PyNode(crv)
            node = pm.PyNode(node)
            pm.parent(crv, self.loft_build_crv_grp)
            pm.setAttr('{}.relativeValue'.format(node), True)
            # _eyeball_loft_build_crvs.append(crv)
            self.pymel_limb.connect_element(crv, 'eyeball_loft_build_crvs')
            # _eyeball_nodes.append(node)
        # self.eyeball_loft_build_crvs = _eyeball_loft_build_crvs
        # self.eyeball_nodes = _eyeball_nodes

    def _create_system_attributes(self):
        eyeball_radius_attr = attributes.add_attr(
            self.system_grp, 'double', 'eyeball_radius')
        eyeball_aperture_attr = attributes.add_attr(
            self.system_grp, 'double', 'eyeball_aperture')
        eyeball_tip_attr = attributes.add_attr(
            self.system_grp, 'double', 'eyeball_tip')

    def _connect_system_attributes(self):
        # Eyeball Radius Attribute
        #   Input
        rig_tools.connect_mult(
            input1=self.pymel_limb.eye_radius_attr,
            input2=self.pymel_limb.eyeball_ratio_attr,
            output=self.pymel_limb.eyeball_radius_attr,
            naming_convention=self.naming_convention)
        #   Output
        pm.connectAttr(
            self.pymel_limb.eyeball_radius_attr,
            self.eyeball_revolve_crv_node.radius)
        self.eyeball_revolve_crv_info = self._create_node(
            'eyeball_revolve_crv', 'curveInfo')
        pm.connectAttr(
            self.eyeball_revolve_crv.getShape().worldSpace[0],
            self.eyeball_revolve_crv_info.inputCurve)
        pm.connectAttr(
            self.eyeball_revolve_crv_info.controlPoints[10].xValue,
            self.pymel_limb.eyeball_tip_attr)
        pm.connectAttr(
            self.eyeball_revolve_crv_info.controlPoints[10].zValue,
            self.pymel_limb.eyeball_aperture_attr)

    def _create_lofted_surface(self):
        loft_nodes = pm.loft(
            self.eyeball_loft_build_crvs,
            d=1, ch=True,
            n=self._get_name('eyeball_lofted', 'nurbsSurface', self.side_name))
        self.eyeball_lofted_surf = loft_nodes[0]
        self.eyeball_surf_node = loft_nodes[1]

        if not self.lofted_surf_grp:
            raise RuntimeError('self.lofted_surf_grp not found ({})'.format(
                self.lofted_surf_grp))
        pm.parent(self.eyeball_lofted_surf, self.lofted_surf_grp)

    def _create_system_msh(self):
        # generate poly geometry
        self.system_msh = convert_geometries.convert_nurbs_to_poly(
            self.eyeball_lofted_surf, name=self._get_name(
                '{}_system'.format(self.name), 'mesh', self.side_name))
        pm.parent(self.system_msh, self.system_msh_grp)
        LOGGER.debug('self.system_msh: {} ({})'.format(
            self.system_msh, repr(self.system_msh)))

    def _create_transparency_ramp(self):
        """
        Create a radial transparency ramp to simulate the eyeball fading over
        the iris.
        """
        self.eyeball_ramp = self._create_node(self.name, 'ramp')
        pm.setAttr('{}.type'.format(self.eyeball_ramp), 4)
        self.eyeball_ramp.interpolation.set(4)
        self.eyeball_ramp.colorEntryList[0].position.set(0.242)
        self.eyeball_ramp.colorEntryList[1].position.set(0.2)
        self.eyeball_ramp.colorEntryList[0].color.set([0, 0, 0])
        self.eyeball_ramp.colorEntryList[1].color.set([1, 1, 1])

        self.eyeball_p2t = self._create_node(self.name, 'place2dTexture')
        self.eyeball_p2t.coverageU.set(0.5)
        self.eyeball_p2t.coverageV.set(0.5)
        self.eyeball_p2t.translateFrameU.set(0.462)
        self.eyeball_p2t.translateFrameV.set(0.445)

        pm.connectAttr(self.eyeball_p2t.outUV, self.eyeball_ramp.uv)
        pm.connectAttr(
            self.eyeball_p2t.outUvFilterSize, self.eyeball_ramp.uvFilterSize)

    def _create_offset_ramps(self):
        """
        Create 2 ramps (one for U and on for V) to fill with opaque black color
        the rest of the UDIM that is not covered by the radial transparency
        ramp
        """
        ramps = []
        for i, (channel, values) in enumerate((
                ('v', [0.445, 0.934]), ('u', [0.462, 0.967066]))):
            ramp = self._create_node(
                '{}_{}_offset'.format(self.name, channel), 'ramp')
            ramp.interpolation.set(0)
            pm.setAttr('{}.type'.format(ramp), i)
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
        LOGGER.debug(
            'self.shader ({}): {}'.format(type(self.shader), self.shader))
        pm.connectAttr(self.u_offset_ramp.outColor, self.shader.transparency)

    def _unfold_uvs(self):
        LOGGER.debug('self.abs_primary_axis_name: {}'.format(
            self.abs_primary_axis_name))
        pm.polyProjection(
            self.system_msh.faces, ch=False, type='Planar', ibd=True,
            md=self.abs_primary_axis_name)
        pm.polyMapCut(
            self.system_msh.e[369], self.system_msh.e[371],
            self.system_msh.e[373], self.system_msh.e[375],
            self.system_msh.e[377], self.system_msh.e[379],
            self.system_msh.e[381], self.system_msh.e[383],
            self.system_msh.e[385], self.system_msh.e[387],
            self.system_msh.e[389], self.system_msh.e[391],
            self.system_msh.e[393], self.system_msh.e[395],
            self.system_msh.e[397], self.system_msh.e[399],
            ch=True)
        pm.polyEditUV(
            self.system_msh.map[0:191],
            self.system_msh.map[352:367],
            u=0, v=-1.0)

        # l: 192:351 front
        # l: 0:191 + 352:367 back

        # Unfold
        scene.load_plugin('Unfold3D')
        shells = [
            [self.system_msh.map[192:351], ],
            [self.system_msh.map[0:191], self.system_msh.map[352:367]]
        ]
        shell = shells[1] if sum(self.primary_axis) > 0 else shells[0]
        pm.polyFlipUV(
            shell, flipType=0, local=True, usePivot=True, pivotU=0.5,
            pivotV=-0.5, cutUV=1)

        # raise RuntimeError('stop')
        for shell in shells:
            pm.u3dOptimize(
                shell, iterations=8, power=1, surfangle=1,
                borderintersection=False, triangleflip=True, mapsize=1024,
                roomspace=0)

        pm.polyEditUV(shells[1], u=-0.738093, v=0.32150171)
        pm.polyNormalizeUV(
            self.system_msh.map[0:367], normalizeType=1,
            preserveAspectRatio=True, centerOnTile=True, normalizeDirection=0)

    #  __        __          __            ___ ___       __   __   __
    # |__) |  | |__) |    | /  `     |\/| |__   |  |__| /  \ |  \ /__`
    # |    \__/ |__) |___ | \__,     |  | |___  |  |  | \__/ |__/ .__/
    def create_msh(self):
        self._create_control_attributes()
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
