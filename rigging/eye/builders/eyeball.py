import logging
import pymel.core as pm
from smks_core.utils.maya import attributes, convert_geometries, scene
from smks_core.rigging import tools as rig_tools
from smks_core.rigging.eye import tools as eye_tools
from . import base
import pprint


class Eyeball(base.Base):
    #  __   __   __   __   ___  __  ___    ___  __
    # |__) |__) /  \ |__) |__  |__)  |  | |__  /__`
    # |    |  \ \__/ |    |___ |  \  |  | |___ .__/
    # Distant properties
    default_eyeball_ratio = eye_tools.ctrl_property('default_eyeball_ratio')
    default_eyeball_sections = eye_tools.ctrl_property(
        'default_eyeball_sections')
    naming_convention = eye_tools.ctrl_property('naming_convention')
    eyeball_color = eye_tools.ctrl_property('eyeball_color')
    primary_axis = eye_tools.ctrl_property('primary_axis')
    # reverse = eye_tools.ctrl_property('reverse')
    iris_fade_crv = eye_tools.ctrl_property('iris_fade_crv')
    primary_axis_name = eye_tools.ctrl_property('primary_axis_name')
    abs_primary_axis_name = eye_tools.ctrl_property('abs_primary_axis_name')
    # ffd = eye_tools.ctrl_property('ffd')

    # Local properties
    eyeball_revolve_crv = eye_tools.ctrl_property('eyeball_revolve_crv', '')
    eyeball_revolve_crv_node = eye_tools.ctrl_property(
        'eyeball_revolve_crv_node', '')
    eyeball_tip_attr = eye_tools.ctrl_property('eyeball_tip_attr', '')
    eyeball_radius_attr = eye_tools.ctrl_property('eyeball_radius_attr', '')
    eyeball_aperture_attr = eye_tools.ctrl_property(
        'eyeball_aperture_attr', '')
    eyeball_loft_build_crvs = eye_tools.ctrl_property(
        'eyeball_loft_build_crvs', '')
    eyeball_revolve_surf = eye_tools.ctrl_property(
        'eyeball_revolve_surf', '')
    msh = eye_tools.ctrl_property('eyeball_msh', '')

    @property
    def system_msh(self):
        return self.controller.eyeball_system_msh

    @system_msh.setter
    def system_msh(self, system_msh):
        self.controller.eyeball_system_msh = system_msh

    #  __   __        __  ___  __        __  ___  __   __
    # /  ` /  \ |\ | /__`  |  |__) |  | /  `  |  /  \ |__)
    # \__, \__/ | \| .__/  |  |  \ \__/ \__,  |  \__/ |  \
    def __init__(self, controller):
        super(Eyeball, self).__init__(controller)
        self.controller = controller

    #  __   __              ___  ___           ___ ___       __   __   __
    # |__) |__) | \  /  /\   |  |__      |\/| |__   |  |__| /  \ |  \ /__`
    # |    |  \ |  \/  /~~\  |  |___     |  | |___  |  |  | \__/ |__/ .__/
    def _create_control_attributes(self):
        # create control attribute
        attributes.add_attr(self.eye_loc, 'separator', 'eyeball_controls')
        self.eyeball_ratio_attr = attributes.add_attr(
            self.eye_loc, 'double',
            'eyeball_ratio',
            min_value=0.01, max_value=1.0,
            dv=self.default_eyeball_ratio)
        self.eyeball_ratio_attr = pm.Attribute(self.eyeball_ratio_attr)

    def _create_build_curves(self):
        # create circle arc curve
        circle_nodes = pm.circle(
            sw=180, normal=self.secondary_axis,
            n=self._get_name('eyeball_revolve', 'nurbsCurve', self.side))
        self.eyeball_revolve_crv = circle_nodes[0]
        self.eyeball_revolve_crv_node = circle_nodes[1]

        # Apply 90 degrees rotation on Y to get the correct portion of the arc
        # for the eyeball revolve
        self.eyeball_revolve_crv.rotate.set(0, 90, 0)

        pm.parent(self.eyeball_revolve_crv, self.revolve_build_crv_grp)
        logging.debug('self.eyeball_revolve_crv: {}'.format(
            self.eyeball_revolve_crv))

    def _create_nurbs_geometry(self):
        # generate nurbs geometry
        logging.info('self.primary_axis : {}'.format(self.primary_axis))
        logging.debug('self.default_eyeball_sections : {}'.format(
            self.default_eyeball_sections))
        revolve_nodes = pm.revolve(
            self.eyeball_revolve_crv, axis=self.primary_axis,
            sections=self.default_eyeball_sections,
            n=self._get_name(self.name, 'nurbsSurface', self.side))
        self.eyeball_revolve_surf = revolve_nodes[0]
        self.eyeball_revolve_surf_node = revolve_nodes[1]

        # # Reverse Surface
        # if self.reverse:
        #     reverse_surf = self._create_node(
        #         self.name, node_type='reverseSurface')
        #     pm.connectAttr(
        #         self.eyeball_revolve_surf_node.outputSurface,
        #         reverse_surf.inputSurface)
        #     pm.connectAttr(
        #         reverse_surf.outputSurface,
        #         self.eyeball_revolve_surf.getShape().create, force=True)

        pm.parent(self.eyeball_revolve_surf, self.revolved_surf_grp)

    def _create_loft_build_curves(self):
        _eyeball_loft_build_crvs = []
        _eyeball_nodes = []
        for u in range(21):
            crv, node = pm.duplicateCurve(
                self.eyeball_revolve_surf.u[float(u) / 20],
                ch=True,
                rn=0,
                local=0,
                n=self._get_name(
                    'eyeball_loft{}'.format(u + 1),
                    'nurbsCurve', self.side))
            crv = pm.PyNode(crv)
            node = pm.PyNode(node)
            pm.parent(crv, self.loft_build_crv_grp)
            pm.setAttr('{}.relativeValue'.format(node), True)
            _eyeball_loft_build_crvs.append(crv)
            _eyeball_nodes.append(node)
        self.eyeball_loft_build_crvs = _eyeball_loft_build_crvs
        self.eyeball_nodes = _eyeball_nodes

    def _create_system_attributes(self):
        self.eyeball_radius_attr = attributes.add_attr(
            self.system_grp, 'double', 'eyeball_radius')
        self.eyeball_aperture_attr = attributes.add_attr(
            self.system_grp, 'double', 'eyeball_aperture')
        self.eyeball_tip_attr = attributes.add_attr(
            self.system_grp, 'double', 'eyeball_tip')

    def _connect_system_attributes(self):
        # Eyeball Radius Attribute
        #   Input
        rig_tools.connect_mult(
            input1=self.eye_radius_attr,
            input2=self.eyeball_ratio_attr,
            output=self.eyeball_radius_attr,
            naming_convention=self.naming_convention)
        #   Output
        pm.connectAttr(
            self.eyeball_radius_attr, self.eyeball_revolve_crv_node.radius)
        self.eyeball_revolve_crv_info = self._create_node(
            'eyeball_revolve_crv', 'curveInfo')
        pm.connectAttr(
            self.eyeball_revolve_crv.getShape().worldSpace[0],
            self.eyeball_revolve_crv_info.inputCurve)
        pm.connectAttr(
            self.eyeball_revolve_crv_info.controlPoints[10].xValue,
            self.eyeball_tip_attr)
        pm.connectAttr(
            self.eyeball_revolve_crv_info.controlPoints[10].zValue,
            self.eyeball_aperture_attr)

    def _create_lofted_surface(self):
        loft_nodes = pm.loft(
            self.eyeball_loft_build_crvs,
            d=1, ch=True,
            n=self._get_name('eyeball_lofted', 'nurbsSurface', self.side))
        self.eyeball_lofted_surf = loft_nodes[0]
        self.eyeball_surf_node = loft_nodes[1]

        pm.parent(self.eyeball_lofted_surf, self.lofted_surf_grp)

    def _create_system_msh(self):
        # generate poly geometry
        self.system_msh = convert_geometries.convert_nurbs_to_poly(
            self.eyeball_lofted_surf, name=self._get_name(
                '{}_system'.format(self.name), 'mesh', self.side))
        pm.parent(self.system_msh, self.system_msh_grp)
        logging.debug('self.system_msh: {} ({})'.format(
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
        logging.debug(
            'self.shader ({}): {}'.format(type(self.shader), self.shader))
        pm.connectAttr(self.u_offset_ramp.outColor, self.shader.transparency)

    def _unfold_uvs(self):
        logging.info('self.abs_primary_axis_name: {}'.format(
            self.abs_primary_axis_name))
        pm.polyProjection(
            self.system_msh.faces, ch=True, type='Planar', ibd=True,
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
                shell, iterations=8, power=1,surfangle=1,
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

    def create_rig(self):
        logging.info('Creating rig {}'.format(self.__class__.__name__))
        self._bind_skin()

    def add_ffd(self):
        logging.info('self.msh: {}'.format(self.msh))
        logging.info('self.controller.eyeball_msh: {}'.format(
            self.controller.eyeball_msh))
        logging.info('self.controller.model:')
        pprint.pprint(self.controller.model.__dict__)

        self._assign_ffd()
