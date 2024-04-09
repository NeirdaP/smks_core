import pymel.core as pm

from smks_core.logging import LOGGER
from smks_core.maya.rigging.pymonk.settings.pymonk_enum import PymonkEnum

from smks_core.utils.maya.axes import AXES
from smks_core.utils.maya.node_types import NodeTypes
from smks_core.utils.maya.xforms import (update_matrix_position, IDENTITY,
                                         get_distance_between_items, )

from smks_core.maya.rigging.pymonk.limbs.maya_limbs.pymel_limbs.typed_attributes \
    import DoubleAttr
from smks_core.maya.rigging.script_curve import get_curve_dict_from_transforms
from smks_core.maya.rigging.shapes_lib import ShapePresets

from smks_core.maya.rigging.pymonk.builders.rig_builders._abstract_nurbs_rig_builder \
    import _AbstractNurbsRigBuilder
from smks_core.maya.rigging.pymonk.pymonk_exceptions import ExistingTipJointError
from smks_core.maya.rigging.pymonk.limbs.maya_limbs.pymel_limbs.pymel_limb_properties import item_limb_property
from smks_core.maya.rigging.pymonk.limbs.maya_limbs.model.model_attributes import (
    AttributesEnum as Ae)
from smks_core.maya.rigging.pymonk.builders.rig_builders.skin_proxy_builder import (
    SkinProxyBuilder)
from smks_core.utils.python.math_tools import float_range

SYSTEM_NODES = Ae.SYSTEM_NODES


class _BaseIkSplineRigBuilder(_AbstractNurbsRigBuilder):
    """
    Base Ik Spline Rig builder that creates and Ik Spline Chain from skin_joints.
    """
    @staticmethod
    def _check_joints_amount(extended_skin_joints):
        amount = len(extended_skin_joints)
        assert amount == 3, (f'Expected 3 extended_skin_joints, got: {amount} '
                             f'({extended_skin_joints})')

    @staticmethod
    def _get_controls_from_degree(degree):
        """
        Return the amount of Control Vertices for each segment of the limb
        a segment if for instance: shoulder to elbow, elbow to wrist, hip to
        knee, knee to ankle.
        Args:
            degree (int): curve's degree (either 1, 2 or 3)

        Returns (int):
            amount of Control Vertices for each segment of the limb
        """
        if degree == 2:
            return 3
        elif degree == 3:
            return 4
        else:
            raise RuntimeError(f'Expected degree in (2, 3), got: {degree}')
        return len(joints) * 2 - 1  # start, mid, end

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._DELETE_ATTRIBUTES.update({Ae.IK_SPLINE_JOINTS, Ae.BEND_ANIMS,
                                        Ae.STRETCH_AMOUNT, Ae.MASS_COMP_AMOUNT})

        self.base_name = self.label
        self._controls = None
        self.blend_attrs = dict()

        self.curves = []
        self.follicles = []
        self.constraint_nulls = []
        self.radii = []
        # self.blend_locs = []
        self.blend_anim = None
        self.bend_system_grp = None
        self.bend_anim_grp = None
        self.blend_skin = None
        self.segment_length = None
        self.straight_length_attr = None

        self.periodic = False
        self.degree = 3

        # self.use_history = True
        self.name_args['core_name'] = f'{self.label}_ik_spline'

        self._skin_proxy_builder = SkinProxyBuilder(*args, **kwargs)

        self.start_null = None
        self.start_tangent_null = None
        self.end_tangent_null = None
        self.end_null = None

    # Properties for items to be created
    anim_grp = item_limb_property(Ae.ANIM_GRP, None)
    roundness_anim = item_limb_property(Ae.ROUNDNESS_ANIM, None)

    @property
    def skin_proxy_builder(self):
        return self._skin_proxy_builder

    @property
    def mid_skin_joint(self):
        return self.skin_joints[-1]

    @property
    def controls(self):
        """
        Integer property that holds the amount of sub controls desired along
        each bend system.
        :return:
        """
        return self._controls

    @controls.setter
    def controls(self, controls):
        if controls < 2:
            raise ValueError('controls should be at minimum 2.')
        self._controls = controls

    @property
    def roundness_attr(self):
        return pm.PyNode(f'{self.blend_anim}.{Ae.ROUNDNESS}')

    @property
    def tension_attr(self):
        return pm.PyNode(f'{self.system_grp}.{Ae.TENSION}')

    @property
    def reversed_tension_attr(self):
        return pm.PyNode(f'{self.system_grp}.{Ae.REVERSED_TENSION}')

    @property
    def optional_mass_comp_attr(self):
        return self.optional_mass_comp_node.outputR

    def _get_radii_from_joints(self, skin_joints):
        radii = []
        for i, jnt in enumerate(skin_joints):
            radius = jnt.radius.get()
            radii.append((radius, jnt))
            if i != len(self.extended_skin_joints) - 1:
                radii.append((radius, None))
        return radii

    def _create_leader_anim_nulls(self, leader_skin_joints, parent=None):
        """
        Create leader_anim_nulls for every given joint in the
        leader_skin_joints list.
        :param leader_skin_joints:
        :type leader_skin_joints: list, tuple
        :param parent: optional parent node
        :type parent:
        :return: created leader_anim_nulls
        :rtype: list, tuple
        """
        leader_anim_nulls = []
        ref_items_length = len(leader_skin_joints)
        labels = self._get_labels_from_cvs_amount(ref_items_length)
        for i, joint in enumerate(leader_skin_joints):
            null = self._create_bend_anim_null(
                name=labels[i],
                parent=parent,
                pymonk_type=self._get_bend_null_pymonk_type(i,
                                                            ref_items_length),
                matrix=pm.xform(joint, q=True, ws=True, matrix=True)
            )
            leader_anim_nulls.append(null)
        self.start_null = leader_anim_nulls[0]
        self.start_tangent_null = leader_anim_nulls[1]
        self.end_tangent_null = leader_anim_nulls[-2]
        self.end_null = leader_anim_nulls[-1]
        return leader_anim_nulls

    def _connect_leader_anim_nulls(self, start_blend_joint=None,
                                   end_blend_joint=None):
        """
        Connects half roundness attribute into the translations of bend_sys_attr
        Args:
            start_blend_joint:
            end_blend_joint:

        Returns:

        """
        assert ((start_blend_joint and not end_blend_joint)
                or (not start_blend_joint and end_blend_joint)), (
            f'Expected either a start blend joint or an end blend joint, got: '
            f'{start_blend_joint}, {end_blend_joint}.')
        settings = ((self.start_tangent_null, 1), (self.end_tangent_null, -1))
        axis = self.abs_aim_vector_name

        bend_sys_attrs = []
        for end, (null, factor) in enumerate(settings):
            bend_sys_attr = self._get_tangent_sys_attr(end)
            tangent_value_attr = self._get_tangent_value_attr(
                self.segment_length, bend_sys_attr, end)
            LOGGER.info(f'Connecting tangent_value_attr {tangent_value_attr} '
                        f'> {null}.t{axis}')
            pm.connectAttr(tangent_value_attr, pm.PyNode(f'{null}.t{axis}'))

            if self.blend_anim:
                assert self.roundness_attr
                LOGGER.info(f'end: {end}')
                LOGGER.info(f'start_blend_joint: {start_blend_joint}')
                LOGGER.info(f'end_blend_joint: {end_blend_joint}')
                if (not end and start_blend_joint) or (end and end_blend_joint):
                    half_roundness_attr = self._get_half_roundness_attr()
                    LOGGER.info('Connecting half_roundness_attr > '
                                'bend_sys_attr')
                    LOGGER.info(f'half_roundness_attr: {half_roundness_attr}')
                    LOGGER.info(f'bend_sys_attr: {bend_sys_attr}')
                    pm.connectAttr(half_roundness_attr, bend_sys_attr)
            bend_sys_attrs.append(bend_sys_attr)

    def _connect_mass_comp_to_scale(self, item, scale_leader_item=None):
        name = f'{item}_mass_comp_weight'
        model_attribute = DoubleAttr(name, min_value=0, max_value=1, dv=1,
                                     keyable=True)
        mass_comp_weight_attr = self._add_model_attribute(self.bend_system_grp,
                                                          model_attribute)
        weighted_optional_mass_comp_attr = self._get_blended_double_attr(
            attr_1=self.optional_mass_comp_attr, attr_2=1,
            blender=mass_comp_weight_attr, extra_part=name)

        dest_attr = f'{item}.s'
        if scale_leader_item:
            mult_mass_comp_md = self._get_mult_double3_attr(
                weighted_optional_mass_comp_attr, scale_leader_item,
                extra_part='scale_mult', node=True)
            mult_mass_comp_attr = mult_mass_comp_md.output
            pm.connectAttr(mult_mass_comp_attr, dest_attr)
            dest_attr = f'{mult_mass_comp_md}.i1'

        for axis in AXES:
            if axis != self.abs_aim_vector_name:
                pm.connectAttr(weighted_optional_mass_comp_attr,
                               f'{dest_attr}{axis}')

    def _create_micro_anim_nulls(self, ik_spline_joints, parent=None):
        """
        Create a null for each joint in ik_spline_joints list, and apply parent
        and scale constraint between them.
        :param ik_spline_joints: list of joints
        :type ik_spline_joints: tuple, list
        :param parent: optional parent for every created null
        :type parent: pm.nt.Transform, pm.nt.Joint
        :return: newly created follower_anim_nulls
        :rtype: list, tuple
        """
        micro_anim_nulls = []
        for i, joint in enumerate(ik_spline_joints):
            matrix = pm.xform(joint, q=True, ws=True, matrix=True)
            null = self._create_null(**{'name': f'micro_{i + 1}',
                                        'pymonk_type': Ae.MICRO_ANIM_NULLS,
                                        'parent': parent,
                                        'matrix': matrix})
            pm.parentConstraint(joint, null)
            self._connect_mass_comp_to_scale(null)

            # scale strategie 1
            # pm.scaleConstraint(joint, null)

            # scale strategie 2
            # for axis in 'xyz':
            #     source_attr = pm.PyNode(f'{joint}.s{axis}')
            #     dest_attr = pm.PyNode(f'{null}.s{axis}')
            #     pm.connectAttr(source_attr, dest_attr)

            micro_anim_nulls.append(null)
        return micro_anim_nulls

    @staticmethod
    def _mass_constrain_items(leader_nulls, leader_items_dict, follower_items):
        for null, follower_item in zip(leader_nulls, follower_items):
            anim = leader_items_dict.get(null)
            leader_item = anim if anim else null
            pm.parentConstraint(leader_item, follower_item)
            pm.scaleConstraint(leader_item, follower_item)

    def _create_follower_skin_joints_from_anims(self, anims):
        """
        Create anim controllers from given nulls
        :param anims: list of anim controllers
        :type anims: tuple, list
        :return: list of created controllers
        :rtype: list
        """
        follower_skin_joints = []
        for i, anim in enumerate(anims):
            follower_skin_joint = self._create_follower_skin_joint(
                **{'name': f'follower_{i + 1}', 'parent': anim,
                   'matrix': pm.xform(anim, q=True, ws=True, matrix=True)})
            follower_skin_joints.append(follower_skin_joint)
        return follower_skin_joints

    def _create_blend_locator(self, item_a, item_b):
        LOGGER.info(f'Creating blend_loc for {self}')
        blend_loc = self._create_locator(name=f'blend',
                                         parent=self.bend_system_grp)
        blend_attr = self._blend_orients(item_a, item_b, blend_loc, i=0)
        return blend_loc

    def _create_up_locator(self, ref_transform, parent=None):
        """
        create an up locator from ref_transform's matrix.
        Args:
            ref_transform: transform to get the matrix from and place new
            locator with.
            parent: optional parent transform.

        Returns:

        """
        matrix = pm.xform(ref_transform, q=True, ws=True, matrix=True)
        return self._create_locator(name=f'{ref_transform}_up',
                                    parent=parent, matrix=matrix)

    def _get_tangent_sys_attr(self, end, blend_value=0):
        """

        Args:
            end (bool): 0 for start, 1 for end.

        Returns:

        """
        core_name = self.name_args.get('core_name')


        label = self.segment_labels[end]
        model_attribute = DoubleAttr(f'{core_name}_{label}_tangent',
                                     keyable=True,
                                     min_value=0.01,
                                     max_value=0.99,
                                     dv=blend_value)
        lerp_attr = self._add_model_attribute(self.bend_system_grp,
                                              model_attribute)
        return lerp_attr

    def _get_null_to_parent_to_blend_anim(self, start_blend_joint,
                                          end_blend_joint):
        """
        Get the appropriate null to parent to the blend_anim controller (
        e.g. average elbow).
        Args:
            start_blend_joint (pm.nt.Joint, None): start blend joint or None.
            end_blend_joint (pm.nt.Joint, None): end blend joint or None.

        Returns (pm.nt.Transform):
            either self.start_null or self.end_null based on input arguments.
        """
        # constraint start leader anim null by start_blend_joint
        assert start_blend_joint or end_blend_joint, (
            'Expected either a start_blend_joint or an end_blend_joint, got: '
            f'{start_blend_joint}, {end_blend_joint}.')
        if start_blend_joint:
            return self.start_null
        elif end_blend_joint:
            return self.end_null
        raise RuntimeError(f'Unable to get a null to parent from '
                           f'start_blend_joint: {start_blend_joint} and '
                           f'end_blend_joint: {end_blend_joint}.')

    def _parent_leader_anim_nulls(self):
        # parent second as child of first and penultimate to last.
        pm.parent(self.start_tangent_null, self.start_null)
        pm.parent(self.end_tangent_null, self.end_null)

    def _get_half_roundness_attr(self):
        # half_roundness_mdl = self._create_node(NodeTypes.MULT_DOUBLE_LINEAR,
        #                                        extra_part='half_roundness')
        # pm.connectAttr(self.roundness_attr, half_roundness_mdl.input1)
        # half_roundness_mdl.input2.set(0.5)
        half_roundness_rv = self._create_node(NodeTypes.REMAP_VALUE,
                                              extra_part='half_roundness')
        pm.connectAttr(self.roundness_attr, half_roundness_rv.inputValue)
        half_roundness_rv.inputMin.set(0)
        half_roundness_rv.inputMax.set(2)
        half_roundness_rv.outputMin.set(0.01)
        half_roundness_rv.outputMax.set(0.99)
        return half_roundness_rv.outValue

    def _constraint_first_leader_anim_null(self, first_leader_anim_null):
        pm.parentConstraint(self.parent.skin_joints[-1],
                            first_leader_anim_null, mo=True)


    def _create_bend_anims_system_from_bend_joints(self, leader_skin_joints,
                                                   start_couple, end_couple,
                                                   blend_anim=None):
        assert pm.objExists(self.anim_grp), f'Expected anim_grp, got: ' \
                                            f'{self.anim_grp}.'

        start_joint, start_blend_joint = start_couple
        end_joint, end_blend_joint = end_couple
        distance_attr = self._get_distance_between_items_attr(start_joint,
                                                              end_joint,
                                                              extra_part='length')
        model_attribute = DoubleAttr(f'straight_length', keyable=True)
        self.straight_length_attr = self._add_model_attribute(
            self.bend_system_grp, model_attribute)
        pm.connectAttr(distance_attr, self.straight_length_attr)

        radii = [_.radius.get() for _ in leader_skin_joints]

        label = 'leader'
        parent = self._get_best_bend_anim_grp_parent()
        sub_anim_grp = self._create_group(f'{label}_anim', parent=parent)

        kwargs = {'matrix' :pm.xform(start_joint, q=True, ws=True, matrix=True)}
        anim_null = self._create_null(name=f'{label}_anim', parent=sub_anim_grp,
                                      **kwargs)

        pm.parentConstraint(start_joint, anim_null)

        pm.connectAttr(start_joint.sx, anim_null.sx)
        pm.connectAttr(start_joint.sy, anim_null.sy)
        pm.connectAttr(start_joint.sz, anim_null.sz)

        leader_anim_nulls = self._create_leader_anim_nulls(leader_skin_joints,
                                                           parent=anim_null)
        self._parent_leader_anim_nulls()

        leader_anims = self._create_bend_anims_from_nulls(leader_anim_nulls,
                                                          radii=radii)

        self._mass_constrain_items(leader_anim_nulls, leader_anims,
                                   leader_skin_joints)

        # self.constraint_mid_leader_anim_null(start_joint, end_joint,
        #                                      leader_anim_nulls, leader_anims,
        #                                      parent=self.bend_system_grp)

        args = (start_blend_joint, end_blend_joint)
        if blend_anim:
            leader_anim_null = self._get_null_to_parent_to_blend_anim(*args)
            pm.parent(leader_anim_null, blend_anim)
        self._connect_leader_anim_nulls(start_blend_joint=args[0],
                                        end_blend_joint=args[1])

    def _constraint_leader_anim_null_twist_axis(self, leader_joint,
                                                constrained_null):
        """
        UNUSED, replaced bu constraint with end_blend_joint
        Apply an orient constraint on twist axis only (self.aim_vector)
        :param leader_joint:
        :type leader_joint: pm.nt.Joint
        :param constrained_null:
        :type constrained_null: pm.nt.Transform
        """
        abs_aim_vector_name = self.abs_aim_vector_name
        assert abs_aim_vector_name in AXES, f'Expected a ' \
                                            f'self.abs_aim_vector_name in ' \
                                            f'{AXES}, got: ' \
                                            f'{abs_aim_vector_name}.'
        skip_axes = [axis for axis in AXES if axis != abs_aim_vector_name]
        # TODO - Test blend_orient_null instead of orient constraint
        pm.orientConstraint(leader_joint, constrained_null, mo=True,
                            skip=skip_axes)
        # pm.parentConstraint(blend_joint, constrained_null, mo=False)

    def _create_follower_anims_and_joints(self, ik_spline_joints):
        label = 'follower'
        assert pm.objExists(self.anim_grp), f'Expected anim_grp, got: ' \
                                            f'{self.anim_grp}.'
        parent = self._get_best_bend_anim_grp_parent()

        sub_anim_grp = self._create_group(f'{label}_anim', parent=parent)

        micro_anim_nulls = self._create_micro_anim_nulls(ik_spline_joints,
                                                         parent=sub_anim_grp)
        radius = ik_spline_joints[0].radius.get()
        micro_anims = self._create_micro_anims_from_nulls(micro_anim_nulls,
                                                          scale=(1,) * 3,
                                                          radius=radius)
        self._create_follower_skin_joints_from_anims(micro_anims)

    def _create_curve_between_joints(self, start_joint, end_joint,
                                     parent=None, spans=1):
        """
        Create a straight curve between two given transform centers.
        Args:
            start_joint (pm.nt.Joint):
            end_joint: (pm.nt.Joint)
            spans: set to 2 to get 5 CVs. Defaults 1 (4 CVs on a single Span)
        Returns:
            curve transform (pm.nt.Transform)
        """
        LOGGER.info('Creating curve between:')
        LOGGER.info(f'    start_joint: {start_joint}')
        LOGGER.info(f'    end_joint: {end_joint}')
        if not parent:
            parent = self.bend_system_grp
        curve_kwargs = get_curve_dict_from_transforms([start_joint, end_joint])
        linear_build_curve = self._create_curve(name=f'build', **curve_kwargs)
        shape = self._create_node('nurbsCurve', parent=parent)
        rebuild_node = self._create_node('rebuildCurve')
        pm.connectAttr(linear_build_curve.getShape().worldSpace[0],
                       rebuild_node.inputCurve)
        # spans = self._get_degree_to_cvs_amount(3) - 1
        # TODO - FIX spans value with a method if more than 3 controls needed.

        rebuild_node.degree.set(self.degree)
        rebuild_node.spans.set(spans)
        rebuild_node.rebuildType.set(0)  # rebuildType = uniform
        rebuild_node.keepEndPoints.set(True)
        rebuild_node.keepTangents.set(False)
        rebuild_node.keepRange.set(0)
        rebuild_node.fitRebuild.set(False)

        pm.connectAttr(rebuild_node.outputCurve, shape.create)
        transform = shape.getTransform()
        pm.parent(linear_build_curve, self.bend_system_grp)
        linear_build_curve.v.set(False)
        pm.parent(transform, self.bend_system_grp)

        # # TODO - REMOVE CHECK LATER -------------------------------------------
        # cvs_positions = transform.getCVs(space='world')
        # amount_cvs = len(cvs_positions)
        # assert amount_cvs == self.controls, (f'Expected {self.controls} '
        #                                      f'cvs_positions, got: '
        #                                      f'{amount_cvs}.')
        # # ----------------------------------------------------------------------

        return transform

    def _create_ik_spline_joint(self, *args, **kwargs):
        kwargs['pymonk_type'] = Ae.IK_SPLINE_JOINTS
        return self._create_ik_joint(*args, **kwargs)

    def _override_joint_type_with_core_name(self, joint):
        """
        Override the previously set otherType value from the MayaLimbModel with
        the current core_name (arm becomes arm_bend1 or arm_bend2). This is
        especially useful for skin weights mirroring around the knees and
        elbows.
        Args:
            joint (pm.Joint): joint transform (should have the otherType
            attribute)

        Returns: None
        """
        core_name = self.name_args.get('core_name')
        LOGGER.info(f'core_name: {core_name}')
        joint.otherType.set(core_name)

    def _create_follower_skin_joint(self, *args, **kwargs):
        kwargs['pymonk_type'] = Ae.FOLLOWER_SKIN_JOINTS
        follower_skin_joint = self._create_joint(*args, **kwargs)
        old_type = follower_skin_joint.otherType.get()
        LOGGER.info(f'old_type: {old_type}')
        self._override_joint_type_with_core_name(follower_skin_joint)
        new_type = follower_skin_joint.otherType.get()
        LOGGER.info(f'new_type: {new_type}')
        return follower_skin_joint

    @staticmethod
    def _get_evenly_spaced_matrices_along_curve(amount, curve, ref_joint=None):
        """
        Create the queried amount of joints, evenly spaced along the given
        curve.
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
    def _get_cv_matrices_from_curve_cvs(curve, ref_joint=None):
        """
        Get the position of every control vertex
        Args:
            curve (pm.nt.Transform, pm.nt.NurbsCurve):
            ref_joint (pm.nt.Joint):

        Returns (list): list of matrices
        """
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
        kwargs['pymonk_type'] = Ae.LEADER_SKIN_JOINTS
        return self._create_joint(*args, **kwargs)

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

    def _create_leader_skin_joints(self, leader_matrices, radii, parent=None):
        """

        Args:
            leader_matrices (list, tuple): list of matrices
            radii (list, tuple): list of radii
            parent: optional parent.

        Returns (list): list of new leader joints

        """
        assert len(leader_matrices) == len(radii)
        if not parent:
            parent = self.bend_system_grp
        leader_joints = []
        for i, (matrix, radius) in enumerate(zip(leader_matrices, radii)):
            joint = self._create_leader_joint(f'leader_{i + 1}', parent=parent,
                                              radius=radius, matrix=matrix)
            leader_joints.append(joint)

        return leader_joints

    def _create_ik_spline_joints(self, follower_matrices, radius, parent=None):
        if not parent:
            parent = self.bend_system_grp

        ik_spline_joints = []
        for i, matrix in enumerate(follower_matrices):
            joint = self._create_ik_spline_joint(f'ik_spline_{i + 1}',
                                                 parent=parent, radius=radius,
                                                 matrix=matrix)
            parent = joint
            ik_spline_joints.append(joint)
        return ik_spline_joints

    def _add_skin_proxy(self):
        """Add Skin Proxy."""
        # TODO - make sure the second proxy doesn't re-use the same joints.
        if not self.follower_skin_joints:
            LOGGER.error('No follower_joints created yet.')
        if not self.leader_skin_joints:
            LOGGER.error('No leader_skin_joints created yet.')

        joints_list = list(self.follower_skin_joints)
        joints_list.insert(0, self.leader_skin_joints[0])
        joints_list.append(self.leader_skin_joints[-1])

        self.skin_proxy_builder.items = joints_list
        self.skin_proxy_builder.name = self.label
        self.skin_proxy_builder.name_args = self.name_args
        self.skin_proxy_builder.build()

    def _build_segment_bend_systems(self, settings, blend_anim=None):
        for i, ((start_couple), (end_couple)) in enumerate(settings):
            increment = i + 1 if len(settings) > 1 else ''
            self.name_args['core_name'] = f'{self.label}_bend{increment}'
            self.segment_labels = self.limb_labels[i], self.limb_labels[i+1]
            self._build_segment_bend_system(start_couple, end_couple,
                                            blend_anim=blend_anim)

    def _build_segment_bend_system(self, start_couple, end_couple,
                                   blend_anim=None):
        """
        Create follower skin joints along an ik spline and then leader
        skin joints.
        """
        LOGGER.info('Building segment_bend_system...')
        self._create_bend_system_grp()

        start_joint, start_blend_joint = start_couple
        end_joint, end_blend_joint = end_couple

        self.segment_length = get_distance_between_items(start_joint, end_joint)

        leader_curve = self._create_curve_between_joints(start_joint, end_joint,
                                                         parent=None)

        # bend_radius = start_joint.radius.get() * .8
        micro_radius = end_joint.radius.get() * .6

        # micro
        micro_matrices = self._get_evenly_spaced_matrices_along_curve(
            self.sections, leader_curve, ref_joint=start_joint)

        ik_spline_joints = self._create_ik_spline_joints(micro_matrices,
                                                         micro_radius,
                                                         parent=start_joint)

        # bend
        leader_matrices = self._get_cv_matrices_from_curve_cvs(
            leader_curve, ref_joint=start_joint)

        radii = float_range(start=start_joint.radius.get(),
                            end=end_joint.radius.get(),
                            num_values=len(leader_matrices))

        leader_joints = self._create_leader_skin_joints(leader_matrices,
                                                        radii,
                                                        parent=start_joint)

        name = self._get_name(NodeTypes.SKIN_CLUSTER, 'bend_crv')
        skin_cluster = pm.skinCluster(leader_curve, leader_joints, tsb=True,
                                      bindMethod=0, maximumInfluences=1,
                                      obeyMaxInfluences=True, n=name)
        # self._set_skin_weights(leader_curve)

        # Ik Spline
        self._get_length_attr(leader_curve.worldSpace[0])
        self._create_ik_spline(ik_spline_joints, leader_curve,
                               start_twist_item=leader_joints[0],
                               end_twist_item=leader_joints[-1])
        self._create_bend_anims_system_from_bend_joints(leader_joints,
                                                        start_couple,
                                                        end_couple,
                                                        blend_anim=blend_anim)

        # Mass Compensation (add it before creating follower anims and_joints)
        self._add_mass_compensation(ik_spline_joints)

        self._create_follower_anims_and_joints(ik_spline_joints)
        if self.blend_skin and end_blend_joint:
            self._connect_mass_comp_to_scale(self.blend_skin)

        self._add_skin_proxy()

    def _tmp_check_display_attributes(self):
        for attribute_name in (Ae.BEND_ANIMS_DISPLAY, Ae.MICRO_ANIMS_DISPLAY):
            if self.get_attribute(attribute_name):
                raise RuntimeError(f'{self} should not have any '
                                   f'{attribute_name} attribute at this '
                                   f'point.')

    def _add_roundness_attr(self, blend_anim):
        """
        Add roundness attribute on switch_anim to activate the roundness
        feature on the elbow or knee.
        :return: self.switch_anim.roundness attribute (pm.nt.Attribute)
        """
        return self._add_model_attribute(blend_anim, Ae.ROUNDNESS)

    def _add_tension_attr(self):
        return self._add_model_attribute(self.system_grp, Ae.TENSION)

    def _add_reversed_tension_attr(self):
        return self._add_model_attribute(self.system_grp, Ae.REVERSED_TENSION)

    def _get_distance_between_items_attr(self, start_xform, end_xform,
                                         extra_part):
        start_dm = self._get_decompose_matrix_node(start_xform)
        end_dm = self._get_decompose_matrix_node(end_xform)

        node_type = NodeTypes.DISTANCE_BETWEEN
        magnitude_db = self._create_node(item_type=node_type,
                                         extra_part=extra_part)
        pm.connectAttr(start_dm.outputTranslate, magnitude_db.point1)
        pm.connectAttr(end_dm.outputTranslate, magnitude_db.point2)
        return magnitude_db.distance


    def _get_tension_attr(self, transforms):
        """
        connect the tension attribute based on 3 transforms' position.
        Args:
            transforms:

        Returns:

        """
        total_length_attr = self._get_distance_between_items_attr(
            transforms[0], transforms[2], extra_part='total_length')

        length1_attr = self._get_distance_between_items_attr(
            transforms[0], transforms[1], extra_part='length1')
        length2_attr = self._get_distance_between_items_attr(
            transforms[1], transforms[2], extra_part='length2')

        total_length_add = self._create_node(
            item_type=NodeTypes.ADD_DOUBLE_LINEAR, extra_part='total_length')
        pm.connectAttr(length1_attr, total_length_add.input1)
        pm.connectAttr(length2_attr, total_length_add.input2)

        tension_md = self._create_node(item_type=NodeTypes.MULTIPLY_DIVIDE,
                                       extra_part='tension')
        tension_md.operation.set(2)
        pm.connectAttr(total_length_attr, tension_md.input1X)
        pm.connectAttr(total_length_add.output, tension_md.input2X)
        return tension_md.outputX

    def _create_blend_anim(self, blend_joint):
        """
        Create a blend null and anim controller child that both stands at the
        same world matrix position and orientation as given blend joint.
        Args:
            blend_joint (pm.nt.Joint): blended joint with the position
            of the end and a blended orientation between start and end (e.g.
            start=shoulder and end=elbow).

        Returns:

        """
        assert blend_joint, f'Expected a blend_joint, got: {blend_joint}.'

        # radius = self.extended_skin_joints[0].radius.get()
        radius = blend_joint.radius.get()
        scale = (radius,) * 3
        # mid_blend_loc = self._create_blend_locator(*blend_locs)

        kwargs = {'name': self.limb_labels[1],
                  'matrix': pm.xform(blend_joint, q=True, ws=True, matrix=True)}
        null = self._create_null(parent=self.anim_grp, **kwargs)
        blend_anim = self._create_anim(
            parent=null, shape_direction=self.aim_vector,
            shape_preset=ShapePresets.OCTAGON,
            scale= scale,
            pymonk_type=Ae.BEND_ANIMS,
            line_width=PymonkEnum.LEADER_CONTROLLER_WIDTH,
            **kwargs)
        # set_color(blend_anim, self.bend_color)
        self._set_anim_color(blend_anim, self.blend_color)
        # pm.connectAttr(self.bend_anims_display_attr, blend_anim.lodVisibility)

        pm.parentConstraint(blend_joint, null)
        return blend_anim

    def _create_blend_skin(self, blend_joint):
        """
        Create a blend skin joint as a child of self.blend_anim
        Args:
            blend_joint:

        Returns:

        """
        blend_anim = self.blend_anim
        assert blend_anim, (f'Expected a blend_anim controller, '
                            f'got: {blend_anim}.')
        kwargs = {'radius': blend_joint.radius.get(),
                  'parent': self.skin_joints[0],
                  'matrix': pm.xform(blend_anim, q=True, ws=True, matrix=True)}
        blend_skin = self._create_skin_joint(self.limb_labels[1], **kwargs)
        pm.parentConstraint(blend_anim, blend_skin)
        return blend_skin

    @staticmethod
    def _get_settings_from_joints(extended_skin_joints, blend_skin_joints):
        last_joint = None
        last_blend_joint = None
        settings = []
        mid_blend_joint = None
        for i, joint in enumerate(extended_skin_joints):
            blend_joint = None
            if i:
                try:
                    blend_joint = blend_skin_joints[i]
                    mid_blend_joint = blend_joint
                    LOGGER.info(f'mid_blend_joint: {mid_blend_joint}')
                except IndexError as e:
                    LOGGER.warning('Unable to find any blend_skin_joint from '
                                   f'index: {i}.')
                    blend_joint = None
                settings.append([(last_joint, last_blend_joint),
                                 (joint, blend_joint)])
            last_joint = joint
            last_blend_joint = blend_joint
        return settings, mid_blend_joint

    def build(self):
        """
        Create an n subdivisions Nurbs curve with ik spline joints on it.
        """
        self._pre_build()

        try:
            self._create_tip_joint()
        except ExistingTipJointError as e:
            LOGGER.warning(str(e))
        extended_skin_joints = self.extended_skin_joints
        self._check_joints_amount(extended_skin_joints)

        self.radii = self._get_radii_from_joints(extended_skin_joints)
        self.controls = self._get_controls_from_degree(self.degree)
        self.anim_grp = self.create_anim_grp()

        for attribute_name in (Ae.BEND_ANIMS_DISPLAY, Ae.MICRO_ANIMS_DISPLAY):
            self.add_attribute(attribute_name)

        self._initialize_attribute(Ae.STRETCH_AMOUNT)
        self._initialize_attribute(Ae.MASS_COMP_AMOUNT)

        blend_skin_joints = self.blend_skin_joints
        settings, mid_blend_joint = self._get_settings_from_joints(
            extended_skin_joints, blend_skin_joints)
        LOGGER.info(f'mid_blend_joint: {mid_blend_joint}')

        LOGGER.info(f'len(settings): {len(settings)}')

        if len(settings) > 1:
            # tension attr
            self._add_tension_attr()
            self._add_reversed_tension_attr()
            tension_attr = self._get_tension_attr(extended_skin_joints)
            pm.connectAttr(tension_attr, self.tension_attr)
            reversed_tension_attr = self._get_reversed_attr(self.tension_attr)
            pm.connectAttr(reversed_tension_attr, self.reversed_tension_attr)

            self.blend_anim = self._create_blend_anim(mid_blend_joint)
            LOGGER.info(f'self.blend_anim: {self.blend_anim}')
            self.blend_skin = self._create_blend_skin(mid_blend_joint)
            self._add_roundness_attr(self.blend_anim)

        self._build_segment_bend_systems(settings, blend_anim=self.blend_anim)

        self._constraint_first_leader_anim_null(self.bend_extreme_anim_nulls[0])

        self._create_or_update_limb_anim_set((Ae.BEND_ANIMS,
                                              Ae.BEND_EXTREME_ANIMS,
                                              Ae.MICRO_ANIMS))

        self._post_build()
