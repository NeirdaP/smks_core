import pymel.core as pm

from smks_core.utils.maya.axes import AXES
from smks_core.logging import LOGGER
from smks_core.rigging.pymonk.builders.rig_builders._abstract_nurbs_rig_builder\
    import _AbstractNurbsRigBuilder
from smks_core.rigging.smart_create import get_matrix_from_position
from smks_core.utils.maya.axes import get_axis_from_vector
from smks_core.utils.maya.node_types import NodeTypes
from smks_core.utils.maya.xforms import update_matrix_position, IDENTITY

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

from smks_core.rigging.pymonk.settings.pymonk_enum import PymonkEnum
from smks_core.rigging.pymonk.limbs.maya_limbs.pymel_limbs.\
    pymel_limb_exceptions import ExistingTipJointError, \
    MissingPymelLimbAttributeError
from smks_core.rigging.pymonk.limbs.maya_limbs.pymel_limbs.\
    pymel_limb_properties import item_limb_property
from smks_core.rigging.pymonk.limbs.maya_limbs.pymel_limbs.\
    pymel_limb_attributes import AttributesEnum
from smks_core.rigging.pymonk.builders.rig_builders.skin_proxy_builder \
    import SkinProxyBuilder

SYSTEM_NODES = AttributesEnum.SYSTEM_NODES


class BaseIkSplineRigBuilder(_AbstractNurbsRigBuilder):
    """
    Base Ik Spline Rig builder that creates and Ik Spline Chain from skin_joints.
    """

    def __init__(self, pymel_limb, limb_settings):
        super(BaseIkSplineRigBuilder, self).__init__(pymel_limb, limb_settings)

        try:
            self.sections = self.pymel_limb.ribbon_sections.get()
        except MissingPymelLimbAttributeError as e:
            # TO REMOVE LATER
            LOGGER.warning(f'{e}. Forcing 5 sections.')
            self.sections = 5

        self.base_name = self.pymel_limb.label
        self._controls = None

        self.curves = []
        self.follicles = []
        self.constraint_nulls = []
        self.radii = []
        self.bend_system_grp = None

        self.periodic = False

        # self.u_joints = 1
        # self.v_joints = int(self.sections)

        # self.use_history = True
        self.name_args['core_name'] = f'{self.limb_name}_ik_spline'

        self._skin_proxy_builder = SkinProxyBuilder(pymel_limb, limb_settings)

    # Properties for items to be created
    anim_grp = item_limb_property('anim_grp', None)
    # ribbon_geometry = item_limb_property('ribbon_geometry', None)

    @property
    def skin_proxy_builder(self):
        return self._skin_proxy_builder

    @property
    def mid_skin_joint(self):
        return self.skin_joints[-1]

    @property
    def controls(self):
        return self._controls

    @controls.setter
    def controls(self, controls):
        if controls < 2:
            raise ValueError('controls should be at minimum 2.')
        self._controls = controls

    @property
    def leader_skin_joints(self):
        return self.pymel_limb.get_connected_elements(
            AttributesEnum.LEADER_SKIN_JOINTS)

    @property
    def follower_skin_joints(self):
        follower_skin_joints = self.pymel_limb.get_connected_elements(
            AttributesEnum.FOLLOWER_SKIN_JOINTS)
        LOGGER.debug(f'follower_skin_joints: {follower_skin_joints}')
        return follower_skin_joints

    def _initialize_parameters(self):
        LOGGER.debug(f'skin_joints: {self.skin_joints}')
        mid_joint = self.skin_joints[-1]
        LOGGER.debug(f'mid_joint: {mid_joint}')
        controllers = self.extended_skin_joints

        for i, jnt in enumerate(self.extended_skin_joints):
            LOGGER.info(f'i: {i}')
            radius = jnt.radius.get()
            LOGGER.info(f'    appending radius: {radius}...')
            self.radii.append((radius, jnt))
            if i != len(self.extended_skin_joints) - 1:
                LOGGER.info(f'    appending radius: {radius}...')
                self.radii.append((radius, None))
        self.controls = len(controllers) * 2 - 1  # start, mid, end

        LOGGER.debug('self.skin_joints:')
        for i, joint in enumerate(self.skin_joints):
            LOGGER.debug(f'    - [{i}] {joint}')

    def _create_bend_system_grp(self):
        """
        Create a self.bend_system_grp that will receive all necessary attribute to
        modify the bend settings.
        """
        self.bend_system_grp = self._create_group(
            'system', parent=self.system_grp,
            pymonk_type=AttributesEnum.BEND_SYSTEM_GROUPS)
        if not self.bend_system_grp:
            raise RuntimeError('No system_grp were created.')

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
        return add_attr(self.bend_system_grp, *args, **kwargs)

    def _create_anims(self):
        """Create Ribbon Controllers for both follower and leader joints."""
        self.create_anim_grp()
        if not self.anim_grp:
            raise RuntimeError('No anim_grp could be created')

        for attribute_name in (AttributesEnum.LEADERS_DISPLAY,
                               AttributesEnum.FOLLOWERS_DISPLAY):
            self.pymel_limb.add_attr('bool', attribute_name)

        settings = ((self.follower_skin_joints,
                     ShapePresets.SQUARE, (1,) * 3, 'follower'),
                    (self.leader_skin_joints,
                     ShapePresets.ROUNDARROW, (1, ) * 3, 'leader'))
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

    def _create_curve_between_joints(self, start_joint, end_joint, parent=None):
        """
        Create a straight curve between two given transform centers.
        :param start_joint:
        :type start_joint: pm.nt.Joint
        :param end_joint:
        :type end_joint: pm.nt.Joint
        :return: curve transform
        :rtype: pm.nt.Transform
        """
        if not parent:
            parent = self.bend_system_grp
        curve_kwargs = get_curve_dict_from_transforms([start_joint, end_joint])
        linear_build_curve = self._create_curve(name=f'build', **curve_kwargs)
        shape = self._create_node('nurbsCurve', parent=parent)
        rebuild_node = self._create_node('rebuildCurve')
        pm.connectAttr(linear_build_curve.getShape().worldSpace[0],
                       rebuild_node.inputCurve)
        spans = self._get_degree_to_cvs_amount(3) - 1
        rebuild_node.spans.set(2)
        rebuild_node.degree.set(3)
        # rebuild_node.rebuildType.set(0)
        rebuild_node.keepEndPoints.set(1)
        rebuild_node.keepTangents.set(1)
        rebuild_node.keepRange.set(1)
        pm.connectAttr(rebuild_node.outputCurve, shape.create)
        transform = shape.getTransform()
        pm.parent(linear_build_curve, self.bend_system_grp)
        linear_build_curve.v.set(False)
        pm.parent(transform, self.bend_system_grp)
        return transform

    def _create_follower_joint(self, *args, **kwargs):
        kwargs['pymonk_type'] = AttributesEnum.FOLLOWER_SKIN_JOINTS
        return super(BaseIkSplineRigBuilder, self)._create_joint(*args,
                                                                 **kwargs)

    @staticmethod
    def _get_evenly_spaced_matrices_along_curve(amount, curve,
                                                ref_joint=None):
        """
        Create the queried amount of joints, evenly spaced along the given curve.
        :param amount: amount of joint
        :type amount: int
        :param curve: reference curve
        :type curve: pm.nt.Transform
        :param ref_joint: joint to use as a reference to match for its
        orientation matrix and radius attribute.
        :type ref_joint: pm.nt.Joint
        """
        curve_length = pm.arclen(curve)

        if ref_joint:
            assert isinstance(ref_joint, pm.nt.Joint), f'Expected a joint of ' \
                                                       f'type pm.nt.Joint, ' \
                                                       f'got: {ref_joint} of ' \
                                                       f'type {type(ref_joint)}'
            origin_matrix = pm.xform(ref_joint, q=True, ws=True, matrix=True)
        else:
            origin_matrix = IDENTITY

        # Calculate the parameter interval between the points
        param_interval = curve_length / (amount - 1)

        # Iterate through the points and get their coordinates
        matrices = []
        for i in range(amount):
            # Calculate the parameter value for the current point
            parameter = i * param_interval / curve_length

            # Get the position of the point on the curve at the given parameter
            point = pm.pointOnCurve(curve, parameter=parameter,
                                    position=True)
            matrix = update_matrix_position(origin_matrix, point)
            matrices.append(matrix)
        return matrices

    @staticmethod
    def _get_cv_matrices_along_curve(amount, curve, ref_joint=None):
        # Get the position of every control vertex
        cvs_positions = curve.getCVs(space='world')

        if ref_joint:
            assert isinstance(ref_joint, pm.nt.Joint), f'Expected a joint of ' \
                                                       f'type pm.nt.Joint, ' \
                                                       f'got: {ref_joint} of ' \
                                                       f'type {type(ref_joint)}'
            origin_matrix = pm.xform(ref_joint, q=True, ws=True, matrix=True)
        else:
            origin_matrix = IDENTITY

        matrices = []
        for cv_position in cvs_positions:
            matrix = update_matrix_position(origin_matrix, cv_position)
            matrices.append(matrix)
        return matrices

    def _create_leader_joint(self, *args, **kwargs):
        kwargs['pymonk_type'] = AttributesEnum.LEADER_SKIN_JOINTS
        return super(BaseIkSplineRigBuilder, self)._create_joint(*args, **kwargs)

    def _get_ik_spline_forward_axis(self):
        forward_axes = ((1, 0, 0),
                        (-1, 0, 0),
                        (0, 1, 0),
                        (0, -1, 0),
                        (0, 0, 1),
                        (0, 0, -1))
        return forward_axes.index(self.aim_vector)

    def _get_ik_spline_up_axis(self):
        forward_axes = ((0, 1, 0),
                        (0, -1, 0),
                        'Closest Y',
                        (0, 0, 1),
                        (0, 0, -1),
                        'Closest Z',
                        (1, 0, 0),
                        (-1, 0, 0),
                        'Closest X')
        return forward_axes.index(self.up_vector)

    def _create_ik_spline(self, ik_joints, curve, start_twist_item=None,
                          end_twist_item=None):
        """
        create an ik spline on given follower joints
        :param ik_joints:
        :type ik_joints: (pm.nt.Joint, pm.nt.Joint, ...)
        :param start_twist_item:
        :type start_twist_item: pm.nt.Transform, pm.nt.Joint
        :param end_twist_item:
        :type end_twist_item: pm.nt.Transform, pm.nt.Joint
        :return:
        :rtype:
        """
        core_name = self.name_args.get('core_name')
        side = self.name_args.get('side')
        name = self.naming_convention.get_name(core_name=core_name,
                                               item_type=NodeTypes.IK_HANDLE,
                                               side=side,
                                               extra_part='')
        ik_handle, effector = pm.ikHandle(sj=ik_joints[0], ee=ik_joints[-1],
                                          sol='ikSplineSolver', curve=curve,
                                          createCurve=False, parentCurve=False,
                                          n=name)
        pm.parent(ik_handle, self.bend_system_grp)
        if start_twist_item and end_twist_item:
            # activate advanced twist control
            ik_handle.dTwistControlEnable.set(1)
            ik_handle.dWorldUpType.set(4)
            ik_handle.dForwardAxis.set(self._get_ik_spline_forward_axis())
            ik_handle.dWorldUpAxis.set(self._get_ik_spline_up_axis())
            ik_handle.dWorldUpVector.set(self.up_vector)
            ik_handle.dWorldUpVectorEnd.set(self.up_vector)
            pm.connectAttr(start_twist_item.worldMatrix[0],
                           ik_handle.dWorldUpMatrix)
            pm.connectAttr(end_twist_item.worldMatrix[0],
                           ik_handle.dWorldUpMatrixEnd)

    def _create_leader_skin_joints(self, leader_matrices, radius, parent=None):
        if not parent:
            parent = self.bend_system_grp
        leader_joints = []
        for i, matrix in enumerate(leader_matrices):
            joint = self._create_leader_joint(f'leader_{i + 1}', parent=parent,
                                              radius=radius, matrix=matrix)
            leader_joints.append(joint)

        pm.parent(leader_joints[1], leader_joints[0])
        pm.parent(leader_joints[-2], leader_joints[-1])
        return leader_joints

        # length = self.length
        # controls = self.controls
        # aim_vector = self.aim_vector
        #
        # # Create leader skin joints
        # for i in range(controls):
        #     pm.select(clear=True)
        #     # pos = [float(n) * -self.length * .5 for n in self.aim_vector]
        #     pos = [((-length * .5) + (i * (length / (controls - 1)))) * aim
        #            for aim in aim_vector]
        #     # radius = self.extended_skin_joints[i].radius.get()
        #     LOGGER.info(f'Getting index {i} / {controls}...')
        #     # radius, jnt = self.radii[i]
        #     joint = self._create_leader_joint(f'leader_{str(i + 1)}',
        #                                       parent=self.bend_system_grp,
        #                                       radius=radius)
        #     pm.xform(joint, ws=True, t=pos)

    def _create_follower_joints(self, follower_matrices, radius, parent=None):
        if not parent:
            parent = self.bend_system_grp

        follower_joints = []
        for i, matrix in enumerate(follower_matrices):
            joint = self._create_follower_joint(f'follower_{i + 1}',
                                                parent=parent, radius=radius,
                                                matrix=matrix)
            parent = joint
            follower_joints.append(joint)
        return follower_joints

    def _build_segment_bend_system(self, start_joint, end_joint):
        """
        Create follower skin joints along an ik spline and then leader
        skin joints.
        """
        LOGGER.info('Building segment_bend_system...')
        self._create_bend_system_grp()

        leader_curve = self._create_curve_between_joints(start_joint, end_joint,
                                                         parent=None)

        # Followers
        follower_matrices = self._get_evenly_spaced_matrices_along_curve(
            self.sections, leader_curve, ref_joint=start_joint)
        radius = end_joint.radius.get() * .6
        follower_joints = self._create_follower_joints(follower_matrices,
                                                       radius,
                                                       parent=start_joint)

        # Leaders
        leader_matrices = self._get_cv_matrices_along_curve(
            self.controls, leader_curve, ref_joint=start_joint)
        radius = start_joint.radius.get() * .9
        leader_joints = self._create_leader_skin_joints(leader_matrices,
                                                        radius,
                                                        parent=start_joint)
        aim_vector_name = self.aim_vector_name
        assert aim_vector_name in AXES, \
            f'Expected a self.aim_vector_name in {AXES}, got: ' \
            f'{aim_vector_name}.'
        skip_axes = [axis for axis in AXES if axis != aim_vector_name]
        pm.orientConstraint(end_joint, leader_joints[-1], mo=True,
                            skip=skip_axes)
        name = self._get_name(NodeTypes.SKIN_CLUSTER, 'leader_crv')
        skin_cluster = pm.skinCluster(leader_curve, leader_joints, tsb=True,
                                      bindMethod=0, maximumInfluences=1,
                                      obeyMaxInfluences=True, n=name)
        self._set_skin_weights(leader_curve)

        # Ik Spline
        self._get_length_attr(leader_curve)
        self._create_ik_spline(follower_joints, leader_curve,
                               start_twist_item=leader_joints[0],
                               end_twist_item=leader_joints[-1])

        # Mass Compensation
        self._add_mass_compensation()

        self._create_anims()

        self._add_skin_proxy()

    def _tmp_check_display_attributes(self):
        for attribute_name in (AttributesEnum.LEADERS_DISPLAY,
                               AttributesEnum.FOLLOWERS_DISPLAY):
            try:
                if pm.objExists(self.pymel_limb.get_attribute(attribute_name)):
                    raise RuntimeError(f'{self.pymel_limb} should not have any '
                                       f'{attribute_name} attribute at this '
                                       f'point.')
            except MissingPymelLimbAttributeError as e:
                LOGGER.info(str(e))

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
        # super(BaseIkSplineRigBuilder, self)._add_skin_proxy_on_joints(
        #     joints_list)
        self.skin_proxy_builder.items = joints_list
        self.skin_proxy_builder.name = self.limb_name
        self.skin_proxy_builder.name_args = self.name_args
        self.skin_proxy_builder.build()
        if self.system_grp:
            pm.parent(self.skin_proxy_builder.system_grp, self.system_grp)

    def build(self):
        """
        Create a n subdivisions nurbs plane with sticky joints on it.
        """
        self._pre_build()
        # self._tmp_check_display_attributes()
        try:
            self._create_tip_joint()
        except ExistingTipJointError as e:
            LOGGER.warning(str(e))
        #
        self._initialize_parameters()
        #
        last_joint = None
        settings = []
        for i, joint in enumerate(self.extended_skin_joints):
            if i:
                settings.append((last_joint, joint))
            last_joint = joint

        for i, (start_joint, end_joint) in enumerate(settings):
            increment = i + 1 if len(settings) > 1 else ''
            self.name_args['core_name'] = f'{self.limb_name}_bend{increment}'
            self._build_segment_bend_system(start_joint, end_joint)
        #
        # self._create_skin_proxy_curve()
        #
        # if self.use_history:
        #     self._skin_length_build_curves()
        #     self._rebuild_straight_curves()
        #     self._blendshape_curves()
        # else:
        #     self.skin_geometry()
        #
        # self._tmp_check_display_attributes()
        # self._create_anims()

        # self._add_skin_proxy()
        # pm.select(self.system_grp, replace=True)
        # self._attach_ribbon()
        #
        # self._create_or_update_limb_anim_set(
        #     anim_type_attributes=(AttributesEnum.RIBBON_LEADER_ANIMS,
        #                           AttributesEnum.RIBBON_FOLLOWER_ANIMS))
        self._post_build()

    def delete(self):
        pass
