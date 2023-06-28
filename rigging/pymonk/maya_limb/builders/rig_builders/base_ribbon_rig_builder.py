import pymel.core as pm
import smks_core.utils.maya.attributes.add

from smks_core.logging import LOGGER, SPACE, Indent
from smks_core.rigging.ribbon_tools import attach_ribbon
from smks_core.utils.maya.node_types import NodeTypes

from smks_core.utils.python.math_tools import perpendicular_vector

from smks_core.rigging.script_curve import get_curve_dict_from_transforms
from smks_core.rigging.skinning import copy_skin
from smks_core.rigging.blendshape_tools import add_input_blendshape

from smks_core.utils.python.math_tools import similar_float_lists, \
    compare_list_values
from smks_core.utils.maya import axes
from smks_core.utils.maya.attributes import add_attr
from smks_core.utils.maya.display import set_color

from smks_core.rigging import mass_conservation
from smks_core.rigging.shapes_lib import ShapePresets
from smks_core.rigging.xforms import position_to_matrix

from smks_core.rigging.pymonk.pymonk_enum import PymonkEnum
from smks_core.rigging.pymonk.maya_limb.pymel_limb_exceptions import \
    ExistingTipJointError, MissingPymelLimbAttributeError
from smks_core.rigging.pymonk.maya_limb.pymel_limb_properties import \
    item_limb_property
from smks_core.rigging.pymonk.maya_limb.pymel_limb_attributes import \
    AttributesEnum
from smks_core.rigging.pymonk.maya_limb.builders.rig_builders.base_rig_builder \
    import BaseRigBuilder
from smks_core.rigging.pymonk.maya_limb.builders.rig_builders.\
    skin_proxy_builder import SkinProxyBuilder

SYSTEM_NODES = AttributesEnum.SYSTEM_NODES


class BaseRibbonRigBuilder(BaseRigBuilder):
    """
    Ribbon Rig builder that creates Ribbon from skin_joints.
    """

    def __init__(self, pymel_limb, limb_settings):
        super(BaseRibbonRigBuilder, self).__init__(pymel_limb, limb_settings)

        try:
            self.sections = self.pymel_limb.ribbon_sections.get()
        except MissingPymelLimbAttributeError as e:
            # TO REMOVE LATER
            LOGGER.warning(f'{e}. Forcing 5 sections.')
            self.sections = 5

        self.base_name = self.pymel_limb.label
        self._controls = None
        self.add_mid_anims = self.pymel_limb.add_mid_anims

        self.curves = []
        self.follicles = []
        self.constraint_nulls = []
        self.radii = []

        self.periodic = False

        self.u_joints = 1
        self.v_joints = int(self.sections)

        self.use_history = True
        self.name_args['core_name'] = f'{self.limb_name}_ribbon'

        self._skin_proxy_builder = SkinProxyBuilder(pymel_limb, limb_settings)

    # Properties for items to be created
    anim_grp = item_limb_property('anim_grp', None)
    ribbon_geometry = item_limb_property('ribbon_geometry', None)

    @property
    def skin_proxy_builder(self):
        return self._skin_proxy_builder

    @property
    def mid_skin_joint(self):
        return self.skin_joints[-1]

    @property
    def controls(self):
        return self._controls

    @property
    def leader_skin_joints(self):
        return self.pymel_limb.get_connected_elements(
            AttributesEnum.RIBBON_LEADER_SKIN_JOINTS)

    @property
    def follower_skin_joints(self):
        follower_skin_joints = self.pymel_limb.get_connected_elements(
            AttributesEnum.RIBBON_FOLLOWER_SKIN_JOINTS)
        LOGGER.debug(f'follower_skin_joints: {follower_skin_joints}')
        return follower_skin_joints

    @property
    def leader_anim_nulls(self):
        return self.pymel_limb.get_connected_elements(
            AttributesEnum.RIBBON_LEADER_ANIM_NULLS)

    @property
    def leader_anims(self):
        return self.pymel_limb.get_connected_elements(
            AttributesEnum.RIBBON_LEADER_ANIMS)

    @property
    def follower_anims(self):
        return self.pymel_limb.get_connected_elements(
            AttributesEnum.RIBBON_FOLLOWER_ANIMS)

    @property
    def ribbon_leaders_display_attr(self):
        return self.pymel_limb.get_attribute(
            AttributesEnum.RIBBON_LEADERS_DISPLAY)

    @property
    def ribbon_followers_display_attr(self):
        return self.pymel_limb.get_attribute(
            AttributesEnum.RIBBON_FOLLOWERS_DISPLAY)

    @controls.setter
    def controls(self, controls):
        if controls < 2:
            raise ValueError('controls should be at minimum 2.')
        self._controls = controls

    def _initialize_parameters(self):
        LOGGER.debug(f'skin_joints: {self.skin_joints}')
        mid_joint = self.skin_joints[-1]
        LOGGER.debug(f'mid_joint: {mid_joint}')
        self.ribbon_width = mid_joint.radius.get() * .5
        controllers = self.extended_skin_joints
        radius = 1.0

        for i, jnt in enumerate(self.extended_skin_joints):
            LOGGER.info(f'i: {i}')
            radius = jnt.radius.get()
            LOGGER.info(f'    appending radius: {radius}...')
            self.radii.append((radius, jnt))
            if self.add_mid_anims and i != len(self.extended_skin_joints) - 1:
                LOGGER.info(f'    appending radius: {radius}...')
                self.radii.append((radius, None))

        if self.add_mid_anims:
            self.controls = len(controllers) * 2 - 1  # start, mid, end
        else:
            self.controls = len(controllers)

        LOGGER.debug('self.skin_joints:')
        for i, joint in enumerate(self.skin_joints):
            LOGGER.debug(f'    - [{i}] {joint}')

    def _add_attr(self, *args, **kwargs):
        """
        Add a new attribute to self.system_grp
        :param args:
        :type args:
        :param kwargs:
        :type kwargs:
        :return: new attr
        :rtype: pm.Attribute
        """
        return add_attr(self.system_grp, *args, **kwargs)

    def _create_system_grp(self):
        # self.system_grp = pm.createNode(
        #     'transform', name='.'.join([self.base_name, 'system', 'grp']))
        self.system_grp = self._create_group('system',
                                             parent=self.global_system_grp)
        ribbon_attr = self._add_attr(attr_type='string', ln='ribbon',
                                     dv=str(self.__dict__))
        pm.setAttr(ribbon_attr, str(self.__dict__), type='string')
        if not self.system_grp:
            raise RuntimeError('No system_grp were created.')

    def create_anim_grp(self):
        self.anim_grp = self._create_group('anim', parent=self.global_anim_grp)
        # self.anim_grp = pm.createNode(
        #     'transform', name='.'.join([self.base_name, 'anim', 'grp']))
        # return self.anim_grp

    def _create_width_curves(self):
        """
        DEPRECATED - Create width curves (at each desired control point)
        """
        self.curves = []
        for i in range(self.splits):
            offset = -self.length * .5 + (
                        (self.length / (self.splits - 1)) * i)
            curve = pm.curve(
                d=1,
                p=[(0, 0, self.ribbon_width * .5),
                   (0, 0, -self.ribbon_width * .5)],
                k=[0, 1],
                name='_'.join([self.base_name, str(i), 'build', 'crv']))
            position = [a * offset for a in self.aim_vector]
            pm.xform(curve, ws=True, t=position)
            self.curves.append(curve)
        pm.parent(self.curves, self.system_grp)

    def _create_curve(self, *args, pymonk_type=AttributesEnum.SYSTEM_NODES,
                      **kwargs):
        return super(BaseRibbonRigBuilder, self)._create_curve(
            *args, pymonk_type=pymonk_type, **kwargs)

    def _get_degree_to_cvs_amount(self, degree):
        """
        :param degree: 3 for cubic
        :type degree: int
        :return: amount of points based on self.controls and given degree.
        :rtype: int
        """
        if degree != 3:
            raise NotImplementedError('non cubic curves are not yet supported.')
        return (self.controls * degree) - 2

    def _create_length_curves(self, input_name='', degree=1):
        """
        Create in and out length curves base on given degree and input_name.
        :param input_name: optional name. Default is ''
        :type input_name: str
        :param degree: optional degree value. 1 for linear, 3 for cubic.
        Default is 1
        :type degree: int
        :return: list of curve transforms
        :rtype: list
        """
        width = self.ribbon_width  # width of each split
        length = self.length  # length of each split
        aim_vector = self.aim_vector
        up_vector = perpendicular_vector(aim_vector, self.up_vector)
        controls = self.controls

        if degree == 1:
            points_amount = int(controls)
        elif degree == 3:
            points_amount = self._get_degree_to_cvs_amount(degree)
        else:
            raise ValueError(f'Expected either a degree value of 1 or 3, got '
                             f'{degree}.')

        length_step = float(length) / (points_amount - 1)

        curves = []
        # create in and out curves
        for i, _width in enumerate([-1, 1]):
            particle = 'out' if i else 'in'
            if input_name:
                name = f'{particle}_{input_name}'
            else:
                name = particle
            # Create a list to hold the coordinates of all curve points
            points = []
            for j in range(points_amount):
                point = [(-length * .5 + j * length_step) * aim + _width * up
                         for aim, up in zip(aim_vector, up_vector)]
                LOGGER.debug(f'{SPACE}- {j} {point}')
                points.append(point)
            # Print the list of all 2D points
            LOGGER.debug(f'points {len(points)}: ')
            for point in points:
                LOGGER.debug(f'{SPACE}- {point}')
            curve = self._create_curve(name=name, periodic=self.periodic,
                                       **{'p': points})
            pm.parent(curve, self.system_grp)
            curves.append(curve)
        return curves

    def _create_loft_surface(self):
        """
        Create a loft surface
        """
        name = self.naming_convention.get_name(self.name_args.get('core_name'),
                                               'loft',
                                               side=self.name_args.get('side'))
        self.ribbon_geometry, loft_node = pm.loft(self.curves, degree=1,
                                                  autoReverse=False, name=name)

    def _create_build_curves(self):
        """
        Create NurbsCurves that will help creating a NurbsSurface with a loft.
        """
        # self._create_width_curves()
        self.straight_curves = self._create_length_curves('straight_low',
                                                          degree=1)
        self.curves = self._create_length_curves('', degree=3)

    def _create_nurbs_surface_geometry(self):
        self._create_build_curves()
        self._create_loft_surface()
        ribbon_geometry = self.ribbon_geometry
        LOGGER.debug(f'ribbon_geometry: {ribbon_geometry} '
                     f'({type(ribbon_geometry)})')
        pm.select(clear=True)
        pm.parent(ribbon_geometry, self.system_grp)
        if not self.ribbon_geometry:
            raise RuntimeError('No geometry were created.')

    def _create_follicles(self):
        nurbs_surface = self.ribbon_geometry
        # Créez un nouveau follicle pour chaque point de surface sur la
        # surface NURBS
        self.follicles = []
        follicles_grp = self._create_group('follicles', parent=self.system_grp)
        for u in range(self.u_joints):  # Pour chaque point en U
            u_step = 1.0 / self.u_joints
            for v in range(self.v_joints):  # Pour chaque point en V
                v_step = 1.0 / self.v_joints
                name = f'{u}_{v}'

                # follicle_transform = self._create_transform(
                #     extra_part=name, parent=follicles_grp)
                follicle_transform = self._create_node(
                    'transform', extra_part=f'{name}_fol',
                    parent=follicles_grp)
                follicle_shape = self._create_node(
                    'follicle', extra_part=f'{name}',
                    parent=follicle_transform)

                # Attach follicle to NURBS surface
                pm.connectAttr(nurbs_surface.local,
                               follicle_shape.inputSurface)
                pm.connectAttr(nurbs_surface.getShape().worldMatrix[0],
                               follicle_shape.inputWorldMatrix)

                pm.connectAttr(follicle_shape.outRotate,
                               follicle_transform.rotate)
                pm.connectAttr(follicle_shape.outTranslate,
                               follicle_transform.translate)

                # Définissez les paramètres du follicule en fonction des
                # coordonnées UV de la surface NURBS
                pm.setAttr(follicle_shape.parameterU, u_step * .5 + u * u_step)
                pm.setAttr(follicle_shape .parameterV, v_step * .5 + v * v_step)
                self.follicles.append(follicle_transform)

    def _get_half_stretch_ratio_attr(self, curve_from_surf_node,
                                     curve_info_node, half=0):
        """
        Add a half stretch ratio system to calculate the stretch & squash
        ratio on required half of a NurbsCurve.
        :param curve_from_surf_node:
        :return: stretch_ratio attribute
        """
        # get upper/lower stretch amounts
        num_cvs = pm.getAttr(f'{curve_info_node}.controlPoints', size=True)

        half_name = ('start', 'end')[half]
        arclen = self._create_node('arcLengthDimension',
                                   extra_part=half_name, parent=self.system_grp)
        # arclen.uParamValue.set((num_cvs - 1) * .5)
        pm.setAttr(f'{arclen}.uParamValue', (num_cvs - 1) * .5)

        if half:
            # reverseCurve if in end mode (half = 1)
            reverse_curve = self._create_node(
                'reverseCurve', extra_part=f'{self.base_name}_'
                                           f'{half_name[half]}')
            pm.connectAttr(curve_from_surf_node.outputCurve,
                           reverse_curve.inputCurve)
            signed_curve = reverse_curve.outputCurve
        else:
            # use given curve_from_surf as curve for start mode (half = 0)
            signed_curve = curve_from_surf_node.outputCurve

        pm.connectAttr(signed_curve, arclen.nurbsGeometry)

        # divide arcLength value to compare them
        stretch_ratio_md = self._create_node(
            'multiplyDivide', extra_part=f'{half_name}_stretch_ratio')
        stretch_ratio_md.operation.set(2)
        pm.connectAttr(arclen.arcLength, stretch_ratio_md.input1X)
        stretch_ratio_md.input2X.set(arclen.arcLength.get())

        return stretch_ratio_md.outputX

    def _add_mass_compensation(self):
        """Add Mass Compensation."""
        ind = Indent(0)
        LOGGER.debug(f'{ind.nt()}Adding mass compensation on {self.pymel_limb} '
                    f'ribbon...')
        # loft_shape = pm.listRelatives(self.geometry, shapes=True)[0]
        # curve_from_surf_node = pm.createNode('curveFromSurfaceIso',
        #                                      name=f'{self.base_name}_crvFromSurf')
        # curve_info_node = pm.createNode('curveInfo',
        #                                 name=f'{self.base_name}_curveInfo')
        curve_from_surf_node = self._create_node(
            NodeTypes.CURVE_FROM_SURFACE_ISO)
        curve_info_node = self._create_node(NodeTypes.CURVE_INFO)

        LOGGER.debug(f'{ind.nt(1)}curve_from_surf_node: {curve_from_surf_node}')
        LOGGER.debug(f'{ind.nt(1)}curve_info_node: {curve_info_node}')

        # pm.connectAttr(
        #     '{}.worldSpace[0]'.format(loft_shape),
        #     '{}.inputSurface'.format(curve_from_surf_node))
        pm.connectAttr(self.ribbon_geometry.getShape().worldSpace[0],
                       curve_from_surf_node.inputSurface)
        # pm.setAttr(
        #     '{}.isoparmDirection'.format(curve_from_surf_node), 0)
        curve_from_surf_node.isoparmDirection.set(1)
        # pm.setAttr('{}.isoparmValue'.format(curve_from_surf_node), .5)
        curve_from_surf_node.isoparmValue.set(1)
        # pm.connectAttr(
        #     '{}.outputCurve'.format(curve_from_surf_node),
        #     '{}.inputCurve'.format(curve_info_node))
        pm.connectAttr(curve_from_surf_node.outputCurve,
                       curve_info_node.inputCurve)

        self._add_attr('separator', ln='length_info', nn='[LENGTH INFO]')
        rest_length_attr = self._add_attr('double', 'rest_length',
                                          dv=self.length)
        current_length_attr = self._add_attr('double', 'current_length',
                                             dv=self.length)
        self._add_attr('separator', ln='stretch_info', nn='[STRETCH INFO]')
        stretch_ratio_attr = self._add_attr('double', 'stretch_ratio', dv=1.0)
        mass_comp_attr = self._add_attr('double', 'mass_compensation', dv=1.0)

        pm.connectAttr(curve_info_node.arcLength, current_length_attr)
        # divide to get stretch ratio
        stretch_ratio_md = self._create_node('multiplyDivide',
                                             extra_part='stretch_ratio')
        # pm.setAttr('{}.operation'.format(stretch_ratio_md), 2)
        stretch_ratio_md.operation.set(2)
        pm.connectAttr(current_length_attr, stretch_ratio_md.input1X)
        pm.connectAttr(rest_length_attr, stretch_ratio_md.input2X)
        pm.connectAttr(stretch_ratio_md.outputX, stretch_ratio_attr)

        # stretch_ratio_attr = mass_conservation.get_stretch_ratio_attr(
        # self.base_name)

        mass_comp_output = mass_conservation.add_mass_conservation(
            stretch_ratio_attr, core_name=self.base_name, side=self.side_name)
        pm.connectAttr(mass_comp_output, mass_comp_attr)

        for joint in self.follower_skin_joints:
            LOGGER.debug(f'{ind.nt(2)}joint: {joint}')
            for axis in 'xyz':
                LOGGER.debug(f'{ind.nt(3)}axis: {axis}')
                if axis == axes.get_axis_from_vector(self.aim_vector):
                    source = stretch_ratio_attr
                else:
                    source = mass_comp_attr
                LOGGER.debug(f'{ind.nt(3)}source: {source}')
                destination = f'{joint}.s{axis}'
                connections = set(pm.listConnections(destination, p=True))
                if connections:
                    LOGGER.debug(
                        f'{ind.nt(3)}Found {len(connections)} already existing '
                        f'connection on destination attr {destination}')
                    for i, connection in enumerate(connections):
                        LOGGER.debug(f'{ind.nt(4)}- {connection}')

                        name = f'{i + 1}_mass_comp'
                        LOGGER.debug(f'{ind.nt(5)}Creating multDoubleLinear '
                                    f'node with name {name}')
                        mult = self._create_node('multDoubleLinear',
                                                 extra_part=name)
                        pm.connectAttr(connection, f'{mult}.input1')
                        pm.connectAttr(f'{mult}.output', destination,
                                       force=True)
                        destination = f'{mult}.input2'
                pm.connectAttr(source, destination)

        for i in range(2):
            half_stretch_ratio_attr = self._get_half_stretch_ratio_attr(
                curve_from_surf_node, curve_info_node, half=i)

    def _add_skin_proxy(self):
        """Add Skin Proxy."""
        if not self.follower_skin_joints:
            LOGGER.error('No follower_joints created yet.')
        if not self.leader_skin_joints:
            LOGGER.error('No leader_skin_joints created yet.')
        amount = len(self.leader_skin_joints)
        # if amount != 2:
        #     LOGGER.warning(f'Expected 2 leader_skin_joints, got: {amount}.')

        joints_list = list(self.follower_skin_joints)
        joints_list.insert(0, self.leader_skin_joints[0])
        joints_list.append(self.leader_skin_joints[-1])

        self.skin_proxy_builder.items = joints_list
        self.skin_proxy_builder.name = self.limb_name
        self.skin_proxy_builder.build()
        if self.system_grp:
            pm.parent(self.skin_proxy_builder.system_grp, self.system_grp)

    # def skin_width_build_curves(self):
    #     """Skin Build Curves."""
    #     for curve, joint in zip(self.curves, self.leader_skin_joints):
    #         pm.skinCluster(curve, joint, tsb=True)

    @staticmethod
    def _set_skin_weights(curve):
        """
        Set skinWeights of the given curve based on the actual distance
        between CV and the two nearest joints.
        :param curve:
        :type curve:
        :return:
        :rtype:
        """
        # get the number of CVs in the curve
        num_cvs = curve.numCVs()
        # loop through each CV and print its position
        for i in range(num_cvs):
            cv_pos = curve.getCV(i)
            print(f"CV {i}: {cv_pos}")

    def _create_skin_proxy_curve(self):
        joints = self.leader_skin_joints

        curve_kwargs = get_curve_dict_from_transforms(joints)
        self.skin_proxy_curve = self._create_curve(name='skin_proxy',
                                                   periodic=False,
                                                   **curve_kwargs)
        skin_cluster = pm.skinCluster(self.skin_proxy_curve, joints, tsb=True,
                                      bindMethod=0, maximumInfluences=1,
                                      obeyMaxInfluences=True,
                                      n=f'{self.skin_proxy_curve}_skinCluster')
        pm.parent(self.skin_proxy_curve, self.system_grp)
        pm.skinCluster(skin_cluster, edit=True, maximumInfluences=2)

    def _skin_length_build_curves(self):
        """Skin Build Curves."""
        for curves in (self.straight_curves, self.curves):
            for curve in curves:
                copy_skin(self.skin_proxy_curve, curve)

    def _rebuild_straight_curves(self):
        for i, curve in enumerate(self.straight_curves):
            particle = 'out' if i else 'in'
            name = f'straight_{particle}'
            shape = self._create_node('nurbsCurve', extra_part=name,
                                      parent=self.system_grp)
            rebuild_node = self._create_node('rebuildCurve', extra_part=name)
            pm.connectAttr(curve.getShape().worldSpace[0],
                           rebuild_node.inputCurve)
            spans = self._get_degree_to_cvs_amount(3) - 1
            rebuild_node.spans.set(spans)
            rebuild_node.degree.set(1)
            rebuild_node.rebuildType.set(0)
            rebuild_node.keepEndPoints.set(1)
            rebuild_node.keepTangents.set(1)
            rebuild_node.keepRange.set(1)
            pm.connectAttr(rebuild_node.outputCurve, shape.create)
            transform = shape.getTransform()
            pm.parent(transform, self.system_grp)
            self.straight_curves[i] = transform

    def _blendshape_curves(self):
        """
        Create a blendshape node to deform main_crv to follow straight_crv
        and/or round_crv.
        :return:
        :rtype:
        """
        blend_shape_nodes = []
        for curves in zip(self.straight_curves, self.curves):
            LOGGER.info(f'curves: {curves}')
            # node = pm.blendShape(*curves, topologyCheck=True)
            node = add_input_blendshape(
                *curves, front_of_chain=False, prefix='', topology_check=True,
                naming_convention=self.naming_convention)
            blend_shape_nodes.append(node)
        return blend_shape_nodes

    def skin_geometry(self):
        """Skin Geometry."""
        pm.skinCluster(self.ribbon_geometry, self.leader_skin_joints, tsb=True)

    def _create_leader_anim_null(
            self, *args, pymonk_type=AttributesEnum.RIBBON_LEADER_ANIM_NULLS,
            **kwargs):
        import logging
        LOGGER.debug('Creating leader_anim_null...')
        LOGGER.debug(f'args: {args}')
        LOGGER.debug(f'kwargs: {kwargs}')
        LOGGER.debug(f'pymonk_type: {pymonk_type}')
        null = self._create_null(*args, pymonk_type=pymonk_type, **kwargs)
        return null

    def _create_follower_controller(
            self, *args, pymonk_type=AttributesEnum.RIBBON_FOLLOWER_ANIMS,
            **kwargs):
        follower_anim = self._create_anim(
            *args, line_width=PymonkEnum.RIBBON_FOLLOWER_CONTROLLER_WIDTH,
            pymonk_type=pymonk_type, **kwargs)
        pm.connectAttr(self.ribbon_followers_display_attr,
                       follower_anim.lodVisibility)
        return follower_anim

    def _create_leader_controller(
            self, *args, pymonk_type=AttributesEnum.RIBBON_LEADER_ANIMS,
            **kwargs):
        leader_anim = self._create_anim(
            *args, line_width=PymonkEnum.RIBBON_LEADER_CONTROLLER_WIDTH,
            pymonk_type=pymonk_type, **kwargs)
        pm.connectAttr(self.ribbon_leaders_display_attr,
                       leader_anim.lodVisibility)
        return leader_anim

    def _create_anims(self):
        """Create Ribbon Controllers for both follower and leader joints."""
        self.create_anim_grp()
        if not self.anim_grp:
            raise RuntimeError('No anim_grp could be created')

        for attribute_name in (AttributesEnum.RIBBON_LEADERS_DISPLAY,
                               AttributesEnum.RIBBON_FOLLOWERS_DISPLAY):
            self.pymel_limb.add_attr('bool', attribute_name)

        settings = (
            (self.follower_skin_joints,
             ShapePresets.SQUARE, (1,) * 3, 'follower'),
            (self.leader_skin_joints,
             ShapePresets.ROUNDARROW, (1, ) * 3, 'leader')
        )
        follicles = self.follicles
        aim_vector = self.aim_vector
        anim_grp = self.anim_grp

        for joints, shape_type, scale, label in settings:
            sub_anim_grp = self._create_group(f'{label}_anim', parent=anim_grp)
            for i, joint in enumerate(joints):
                increment = i + 1
                matrix = pm.xform(joint, q=True, ws=True, matrix=True)
                kwargs = {'name': f'{label}_{increment}',
                          'parent': sub_anim_grp,
                          'matrix': matrix}
                if label == 'leader':
                    null = self._create_leader_anim_null(**kwargs)
                else:
                    null = self._create_null(**kwargs)
                kwargs.update({'shape_direction': aim_vector,
                               'shape_preset': shape_type,
                               'parent': null,
                               'scale': [_ * joint.radius.get() for _ in scale]
                               })
                if label == 'follower':
                    controller = self._create_follower_controller(**kwargs)
                elif label == 'leader':
                    controller = self._create_leader_controller(**kwargs)
                else:
                    raise NameError(f'Unrecognized label \'{label}\'.')

                # Check controller matrix
                controller_matrix = pm.xform(controller, q=True, ws=True,
                                             matrix=True)
                if not similar_float_lists(controller_matrix, matrix):
                    raise ValueError(f'Expected matrix:\n{matrix}\nfor new '
                                     f'controller {controller}, got:\n'
                                     f'{controller_matrix}')

                ik_color = PymonkEnum.SIDE_TO_COLOR_IK.get(self.side_name)
                set_color(controller, ik_color)
                if label == 'follower':
                    pm.parentConstraint(follicles[i], null, mo=True)
                    constraint_null = self.constraint_nulls[i]
                    pm.parentConstraint(controller, constraint_null)
                    pm.scaleConstraint(controller, constraint_null)

                else:
                    pm.parentConstraint(controller, joint)
                    pm.scaleConstraint(controller, joint)

    def _create_leader_joint(self, *args, **kwargs):
        kwargs['pymonk_type'] = AttributesEnum.RIBBON_LEADER_SKIN_JOINTS
        return super(BaseRibbonRigBuilder, self)._create_joint(*args, **kwargs)

    def _create_follower_joint(self, *args, **kwargs):
        kwargs['pymonk_type'] = AttributesEnum.RIBBON_FOLLOWER_SKIN_JOINTS
        return super(BaseRibbonRigBuilder, self)._create_joint(*args, **kwargs)

    def _create_follower_skin_joints(self, width):
        for i, follicle in enumerate(self.follicles):
            name = f'ribbon_follower_{str(i + 1)}'
            follicle_position = pm.xform(follicle, q=True, ws=True, t=True)
            LOGGER.debug(f'follicle_position: {follicle_position}')
            matrix = position_to_matrix(follicle_position)
            LOGGER.debug(f'matrix: {matrix}')
            constraint_null = self._create_null(name, parent=follicle,
                                                matrix=matrix)
            after_matrix = pm.xform(constraint_null, q=True, ws=True,
                                    matrix=True)
            LOGGER.debug(f'after_matrix: {after_matrix}')
            if not all(compare_list_values(matrix, after_matrix)):
                message = f'Expected matrix 1, got 2: ' \
                          f'\n1: {matrix}' \
                          f'\n2: {after_matrix}.'
                raise RuntimeError(message)

            self.constraint_nulls.append(constraint_null)
            joint = self._create_follower_joint(name, parent=constraint_null,
                                                radius=width, matrix=matrix)
            pm.xform(joint, ws=True, ro=(0, 0, 0))

    def _create_leader_skin_joints(self, width):
        length = self.length
        controls = self.controls
        aim_vector = self.aim_vector

        # Create leader skin joints
        for i in range(controls):
            pm.select(clear=True)
            # pos = [float(n) * -self.length * .5 for n in self.aim_vector]
            pos = [((-length * .5) + (i * (length / (controls - 1)))) * aim
                   for aim in aim_vector]
            # radius = self.extended_skin_joints[i].radius.get()
            LOGGER.info(f'Getting index {i} / {controls}...')
            radius, jnt = self.radii[i]
            joint = self._create_leader_joint(f'ribbon_leader_{str(i + 1)}',
                                              parent=self.system_grp,
                                              radius=radius)
            pm.xform(joint, ws=True, t=pos)
            self.leader_skin_joints.append(joint)

    def _create_joints(self):
        """
        Create follower skin joints (bound to follicles) and then leader
        skin joints.
        """
        width = self.ribbon_width
        self._create_follower_skin_joints(width)
        self._create_leader_skin_joints(width)

    def _attach_ribbon(self):
        joints = [jnt for radius, jnt in self.radii]
        attach_ribbon(joints, self.leader_anim_nulls, self.leader_anims)

    def _tmp_check_display_attributes(self):
        for attribute_name in (AttributesEnum.RIBBON_LEADERS_DISPLAY,
                               AttributesEnum.RIBBON_FOLLOWERS_DISPLAY):
            try:
                if pm.objExists(self.pymel_limb.get_attribute(attribute_name)):
                    raise RuntimeError(f'{self.pymel_limb} should not have any '
                                       f'{attribute_name} attribute at this '
                                       f'point.')
            except MissingPymelLimbAttributeError as e:
                LOGGER.info(str(e))

    def build(self):
        """
        Create a n subdivisions nurbs plane with sticky joints on it.
        """
        self._pre_build()
        self._tmp_check_display_attributes()
        try:
            self._create_tip_joint()
        except ExistingTipJointError as e:
            LOGGER.warning(str(e))

        self._initialize_parameters()

        self._create_system_grp()
        self._create_nurbs_surface_geometry()
        self._create_follicles()
        self._create_joints()

        self._create_skin_proxy_curve()

        if self.use_history:
            self._skin_length_build_curves()
            self._rebuild_straight_curves()
            self._blendshape_curves()
        else:
            self.skin_geometry()

        self._tmp_check_display_attributes()
        self._create_anims()

        self._add_mass_compensation()
        self._add_skin_proxy()
        pm.select(self.system_grp, replace=True)
        self._attach_ribbon()

        self._create_or_update_limb_anim_set(
            anim_type_attributes=(AttributesEnum.RIBBON_LEADER_ANIMS,
                                  AttributesEnum.RIBBON_FOLLOWER_ANIMS))
        self._post_build()

    def delete(self):
        pass
