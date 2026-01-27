"""Ribbon Module."""
import pymel.core as pm
from pymel.core.nodetypes import Transform

from pymonk.src.maya.build.builder_utils import create_skin_proxy
from smks_core.src.smks_utils.logging.constants import SPACE
from smks_core.src.smks_utils.logging import LOGGER
from smks_core.src.smks_utils.maths import get_axis_from_vector, Sign

from smks_core.src.maya.decorators import undoable
from smks_core.src.pymel.core.utils import create_controller, create_group
from smks_core.src.maya.core.nodes.dg import MayaDgType
from smks_core.src.maya.rigging.volume_preservation import (
    add_volume_preservation)

# Local Relative Imports
from .nodes.attributes.utils import add_attr


class Ribbon:
    """
    DEPRECATED - Use RibbonRigBuilder instead
    """

    @staticmethod
    def _get_string_axis(axis):
        if all([axis[0] != 0, not axis[1], not axis[2]]):
            return 'x'

    def __init__(self, sections=5, width=1, controls=2):
        """Constructor."""
        self.sections = sections

        self.width = width
        self.length = self.sections

        self.base_name = 'new_ribbon'
        self.side = 'left'

        self.aim_vector = (0, 1, 0)
        self.up_vector = (0, 0, 1)
        self._controls = controls  # start, mid, end

        # Items to be created
        self.geometry = None
        self.system_grp = None
        self.anim_grp = None
        self.leader_skin_joints = []
        self.follower_joints = []

        self.u_joints = 1
        self.v_joints = int(self.length)

    @property
    def controls(self):
        return self._controls

    @controls.setter
    def controls(self, controls):
        if controls < 2:
            raise ValueError('controls should be at minimum 2.')
        self._controls = controls

    @property
    def use_history(self):
        return True

    @property
    def particles(self):
        return ["out", "in"]

    def _create_system_grp(self):
        self.system_grp = pm.createNode(
            'transform', name='.'.join([self.base_name, 'system', 'grp']))
        ribbon_attr = add_attr(self.system_grp, attr_type='string', ln='ribbon',
                               dv=str(self.__dict__))
        pm.setAttr(ribbon_attr, str(self.__dict__), type='string')
        if not self.system_grp:
            raise RuntimeError('No system_grp were created.')

    def create_anim_grp(self):
        self.anim_grp = pm.createNode(
            'transform', name='.'.join([self.base_name, 'anim', 'grp']))
        return self.anim_grp

    @property
    def curves(self):
        if not self._curves:
            # self._curves = self._create_width_curves()
            self._curves = self._create_length_curves()
        return self._curves

    def _create_width_curves(self) -> list[Transform]:
        """
        DEPRECATED
        Create width curves (at each desired control point)
        :return:
        """
        curves = []
        for i in range(self.splits):
            offset = -self.length * .5 + (
                        (self.length / (self.splits - 1)) * i)
            curve = pm.curve(d=1,
                    p=[(0, 0, self.width * .5), (0, 0, -self.width * .5)],
                    k=[0, 1],
                    name='_'.join([self.base_name, str(i), 'build', 'crv']))
            position = [a * offset for a in self.aim_vector]
            pm.xform(curve, ws=True, t=position)
            curves.append(curve)
        pm.parent(curves, self.system_grp)
        return curves

    def _create_length_curves(self):

        width = self.width  # width of each split
        length = self.length  # length of each split
        aim_vector = self.aim_vector
        up_vector = self.up_vector
        controls = self.controls
        points_amount = (controls * 3) - 2
        length_step = float(length) / (points_amount - 1)

        curves = []
        # create in and out curves
        particles = self.particles
        for sign, particle in zip(Sign, particles):
            # Create a list to hold the coordinates of all curve points
            points = []
            for j in range(points_amount):
                _width: float = width * sign.value
                point = [
                    (-length * .5 + j * length_step) * aim + _width * up
                    for aim, up in zip(aim_vector, up_vector)
                ]
                LOGGER.info(f'{SPACE}- {j} {point}')
                points.append(point)
            # Print the list of all 2D points
            LOGGER.info(f'points {len(points)}: ')
            for point in points:
                LOGGER.info(f'{SPACE}- {point}')
            # curve_suffix = 'out' if i else 'in'

            curve = pm.curve(p=points, n=f'{self.base_name}_{particle}')

            # position = [a * offset for a in self.axis]
            # pm.xform(curve, ws=True, t=position)
            curves.append(curve)
        return curves

    def _create_loft_surface(self):
        # Create Loft
        loft_surface, loft_node = pm.loft(
            self.curves,
            degree=1,
            autoReverse=False,
            name='_'.join([self.base_name, 'loft']))

        self.geometry = loft_surface

        # self.geometry, rebuild_node = pm.rebuildSurface(
        #     loft_surface,
        #     constructionHistory=1,
        #     replaceOriginal=1,
        #     rebuildType=0,
        #     endKnots=1,
        #     keepRange=0,
        #     keepControlPoints=0,
        #     keepCorners=0,
        #     spansU=1,
        #     degreeU=3,
        #     spansV=1,
        #     degreeV=1,
        #     tolerance=1000,
        #     fitRebuild=0,
        #     direction=2)

    def _create_build_curves(self):
        # self._create_width_curves()
        self._create_length_curves()

    def _create_geometry(self):
        self._create_loft_surface()

        pm.select(clear=True)
        pm.parent(self.geometry, self.system_grp)
        if not self.geometry:
            raise RuntimeError('No geometry were created.')

    def _create_follicles(self):
        nurbs_surface = self.geometry
        # Créez un nouveau follicule pour chaque point de surface sur la surface NURBS
        self.follicles = []
        for u in range(self.u_joints):  # Pour chaque point en U
            u_step = 1.0 / self.u_joints
            for v in range(self.v_joints):  # Pour chaque point en V
                base_name = f'follicle_{u}_{v}'
                v_step = 1.0 / self.v_joints
                follicle_transform = pm.createNode('transform', n=base_name)
                follicle_shape = pm.createNode('follicle',
                                               p=follicle_transform,
                                               n=f'{base_name}Shape')

                # Attach follicule to NURBS surface
                # pm.connectAttr(nurbs_surface + '.local', follicle_shape + '.inputSurface')
                nurbs_surface.local.connect(follicle_shape.inputSurface)
                # pm.connectAttr(nurbs_surface.getShape() + '.worldMatrix[0]', follicle_shape + '.inputWorldMatrix')
                nurbs_surface.getShape().worldMatrix[0].connect(
                    follicle_shape.inputWorldMatrix)

                # pm.connectAttr(follicle_shape + '.outRotate', follicle_transform + '.rotate')
                follicle_shape.outRotate.connect(follicle_transform.rotate)
                # pm.connectAttr(follicle_shape + '.outTranslate', follicle_transform + '.translate')
                follicle_shape.outTranslate.connect(
                    follicle_transform.translate)

                # Définissez les paramètres du follicule en fonction des coordonnées UV de la surface NURBS
                # pm.setAttr(follicle_shape + '.parameterU', u_step * .5  + u * u_step)
                follicle_shape.parameterU.set(u_step * .5  + u * u_step)
                # pm.setAttr(follicle_shape + '.parameterV', v_step * .5 + v * v_step)
                follicle_shape.parameterV.set(v_step * .5 + v * v_step)
                self.follicles.append(follicle_transform)

    def _get_half_stretch_ratio_attr(self, curve_from_surf_node,
                                     curve_info_node, half=0):
        """
        Add a half stretch ratio system to calculate the stretch & squash ratio on requiredh half of a NurbsCurve.
        :param curve_from_surf_node:
        :return: stretch_ratio attribute
        """
        # get upper/lower stretch amounts
        num_cvs = pm.getAttr(f'{curve_info_node}.controlPoints', size=True)

        half_name = ('start', 'end')[half]
        arclen = pm.createNode('arcLengthDimension',
                               n=f'{self.base_name}_{half_name}')
        # arclen.uParamValue.set((num_cvs - 1) * .5)
        pm.setAttr(f'{arclen}.uParamValue', (num_cvs - 1) * .5)

        if half:
            # reverseCurve if in end mode (half = 1)
            reverse_curve = pm.createNode('reverseCurve',
                                          n=f'{self.base_name}_{half_name[half]}')
            pm.connectAttr(curve_from_surf_node.outputCurve,
                           reverse_curve.inputCurve)
            signed_curve = reverse_curve.outputCurve
        else:
            # use given curve_from_surf as curve for start mode (half = 0)
            signed_curve = curve_from_surf_node.outputCurve

        pm.connectAttr(signed_curve, arclen.nurbsGeometry)

        # divide arcLength value to compare them
        stretch_ratio_md = pm.createNode('multiplyDivide',
                                         n=f'{self.base_name}_'
                                         f'{half_name}_stretch_ratio_md')
        stretch_ratio_md.operation.set(2)
        pm.connectAttr(arclen.arcLength, stretch_ratio_md.input1X)
        stretch_ratio_md.input2X.set(arclen.arcLength.get())

        return stretch_ratio_md.outputX

    def add_mass_compensation(self):
        """Add Mass Compensation."""
        curve_from_surf_node = pm.createNode('curveFromSurfaceIso',
                                             name=f'{self.base_name}_crvFromSurf')
        curve_info_node = pm.createNode('curveInfo',
                                        name=f'{self.base_name}_curveInfo')

        # pm.connectAttr(self.geometry.getShape().worldSpace[0],
        #                curve_from_surf_node.inputSurface)
        self.geometry.getShape().worldSpace[0].connect(
            curve_from_surf_node.inputSurface)
        curve_from_surf_node.isoparmDirection.set(1)
        curve_from_surf_node.isoparmValue.set(1)
        # pm.connectAttr(curve_from_surf_node.outputCurve,
        #                curve_info_node.inputCurve)
        curve_from_surf_node.outputCurve.connect(curve_info_node.inputCurve)
        rest_length = curve_info_node.arcLength.get()

        add_attr(self.system_grp, attr_type='separator', ln='length_info',
                 nn='[LENGTH INFO]')
        rest_length_attr = add_attr(self.system_grp, 'double', 'rest_length',
                                    dv=rest_length)
        current_length_attr = add_attr(self.system_grp, 'double',
                                       'current_length', dv=rest_length)
        add_attr(self.system_grp, attr_type='separator', ln='stretch_info',
                 nn='[STRETCH INFO]')
        stretch_ratio_attr = add_attr(self.system_grp, 'double',
                                      'stretch_ratio', dv=1.0)
        mass_comp_attr = add_attr(self.system_grp, 'double',
                                  'mass_compensation', dv=1.0)

        # pm.connectAttr(curve_info_node.arcLength, current_length_attr)
        curve_info_node.arcLength.connect(current_length_attr)

        # divide to get stretch ratio
        stretch_ratio_md = pm.createNode('multiplyDivide',
                                         n=f'{self.base_name}_stretch_ratio_md')
        # pm.setAttr('{}.operation'.format(stretch_ratio_md), 2)
        stretch_ratio_md.operation.set(2)
        # pm.connectAttr(current_length_attr, stretch_ratio_md.input1X)
        current_length_attr.connect(stretch_ratio_md.input1X)
        # pm.connectAttr(rest_length_attr, stretch_ratio_md.input2X)
        rest_length_attr.connect(stretch_ratio_md.input2X)
        # pm.connectAttr(stretch_ratio_md.outputX, stretch_ratio_attr)
        stretch_ratio_md.outputX.connect(stretch_ratio_attr)

        # stretch_ratio_attr = mass_conservation.get_stretch_ratio_attr(self.base_name)

        mass_comp_output = add_volume_preservation(stretch_ratio_attr,
                                                   core_name=self.base_name,
                                                   side=self.side)
        # pm.connectAttr(mass_comp_output, mass_comp_attr)
        mass_comp_output.connect(mass_comp_attr)

        for joint in self.follower_joints:
            for axis in 'xyz':
                if axis == get_axis_from_vector(self.aim_vector):
                    source = stretch_ratio_attr
                else:
                    source = mass_comp_attr
                destination = f'{joint}.s{axis}'
                connections = pm.listConnections(destination, p=True)
                if connections:
                    for connection in connections:
                        mult = pm.createNode(
                                MayaDgType.MULT_DOUBLE_LINEAR,
                                name=f'{self.base_name}_mass_comp_mult')
                        # pm.connectAttr(connection, f'{mult}.input1')
                        connection.connect(mult.input1)
                        # pm.connectAttr(f'{mult}.output', destination, force=True)
                        mult.output.connect(destination, force=True)
                        destination = mult.input2
                source.connect(destination)

        for i in range(2):
            half_stretch_ratio_attr = self._get_half_stretch_ratio_attr(
                curve_from_surf_node, curve_info_node, half=i)

    def add_skin_proxy(self):
        """Add Skin Proxy."""
        if not self.follower_joints:
            LOGGER.error('No follower_joints created yet.')
        if not self.leader_skin_joints:
            LOGGER.error('No leader_skin_joints created yet.')
        amount = len(self.leader_skin_joints)
        if amount != 2:
            LOGGER.error(
                'There should only be 2 leader_skin_joints and not {}.'.format(
                    amount))

        joints_list = list(self.follower_joints)
        joints_list.insert(0, self.leader_skin_joints[0])
        joints_list.append(self.leader_skin_joints[-1])
        skin_proxy, build_grp = create_skin_proxy(joints_list,
                                                  main_axis=self.aim_vector)
        pm.parent([skin_proxy, build_grp], self.system_grp)

    def skin_width_build_curves(self):
        """Skin Build Curves."""
        for curve, joint in zip(self.curves, self.leader_skin_joints):
            pm.skinCluster(curve, joint, tsb=True)

    def _skin_length_build_curves(self):
        """Skin Build Curves."""
        joints = self.leader_skin_joints
        for curve in self.curves:
            pm.skinCluster(curve, joints, tsb=True, n=f'{curve}_skinCluster')

    def skin_geometry(self):
        """Skin Geometry."""
        pm.skinCluster(self.geometry, self.leader_skin_joints, tsb=True)

    def add_controllers(self):
        """Add Controllers to Ribbon."""
        if not self.create_anim_grp():
            raise RuntimeError('No anim_grp could be created')
        core_name = self.base_name
        settings = (
            (self.follower_joints, 'Square', (1,) * 3, 'follower'),
            (self.leader_skin_joints, 'RoundArrow', (1.6,) * 3, 'leader')
        )
        for joints, shape_type, scale, label in settings:
            anim_grp = pm.createNode(
                'transform', parent=self.anim_grp, name='_'.join(
                    [self.base_name, label, 'anim', 'grp']))
            #
            # rig_tools.rig_items(
            #     joints,
            #     shape_preset=shape_type,
            #     direction=self.aim_vector,
            #     rig_mode='connection',
            #     scale=scale,
            #     # force_parent=anim_grp
            # )
            for i, joint in enumerate(joints):
                matrix = pm.xform(joint, q=True, ws=True, matrix=True)
                null = create_group(core_name=core_name, extra_part=str(i),
                                    parent=anim_grp)
                controller = create_controller(core_name=core_name,
                                               extra_part=str(i), parent=null,
                                               shape_preset=shape_type,
                                               shape_direction=self.aim_vector,
                                               scale=scale)
                pm.xform(null, ws=True, matrix=matrix)
                pm.parentConstraint(controller, joint)
                if label == 'follower':
                    pm.parentConstraint(self.follicles[i], null, mo=True)


    def _create_follower_joints(self):
        """Deprecated"""
        for i, follicle in enumerate(self.follicles):
            pm.select(follicle, replace=True)
            joint = pm.joint(
                radius=self.width,
                n='_'.join([self.base_name, str(i + 1), 'skin']))
            pm.xform(joint, ws=True, ro=(0, 0, 0))
            self.follower_joints.append(joint)
        pm.makeIdentity(self.follower_joints, apply=True)

    def _create_leader_skin_joints(self):
        length = self.length
        width = self.width
        controls = self.controls
        aim_vector = self.aim_vector
        up_vector = self.up_vector
        base_name = self.base_name
        # Create leader skin joints
        for i in range(controls):
            pm.select(clear=True)
            # pos = [float(n) * -self.length * .5 for n in self.aim_vector]
            pos = [
                ((-length * .5) + (i * (length / (controls - 1)) )) * aim for aim in aim_vector]
            self.leader_skin_joints.append(
                pm.joint(p=pos, radius=self.width, n=f'{base_name}_{i}_skin'))

    @undoable
    def create(self):
        """Create an n subdivisions nurbs plane with sticky joints on it."""
        self._create_system_grp()
        self._create_build_curves()
        self._create_geometry()
        self._create_follicles()
        self._create_follower_joints()
        self._create_leader_skin_joints()

        if self.use_history:
            self._skin_length_build_curves()
        else:
            self.skin_geometry()

        self.add_controllers()
        self.add_mass_compensation()
        self.add_skin_proxy()
        pm.select(self.system_grp, replace=True)

    def attach_ribbon(self):
        """Constrain Ribbon."""
        raise NotImplementedError('Please implement first.')
