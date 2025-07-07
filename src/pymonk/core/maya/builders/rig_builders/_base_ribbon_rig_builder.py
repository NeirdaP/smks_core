from typing import List

import pymel.core as pm

from smks_core.src.logging.singletons import LOGGER
from smks_core.src.logging.indent import Indent
from smks_core.src.maya.nodes.attributes.custom_attribute import (
    CustomAttribute)
from smks_core.src.maya.nodes.attributes.get.cmds import (
    get_transform_rotate_order)
from smks_core.src.maya.nodes.dag.shapes.enums import MayaShapeType
from smks_core.src.maya.nodes.rigging.enums import RigDagType
from smks_core.src.maya.nodes.xforms.constants import MAYA_IDENTITY
from smks_core.src.maya.nodes.xforms.enums import RotateOrder
from smks_core.src.pymonk.core.maya.builders.decorators import log_build
from smks_core.src.pymonk.core.maya.builders.rig_builders.\
    _abstract_nurbs_rig_builder import _AbstractNurbsRigBuilder
from smks_core.src.maya.rigging.ribbon_tools import attach_ribbon
from smks_core.src.maya.nodes.dg.enums import MayaDgType

from smks_core.src.maya.nodes.deformers.skin_clusters.utils import (copy_skin,
                                                                    prune_skin_weights,
                                                                    create_destination_skin_cluster_from_source)

from smks_core.src.python.maths.tools import (similar_float_lists,
                                              compare_list_values)

from smks_core.src.maya.nodes.dag.shapes.nurbs_curves.presets.enums import \
    ShapePreset
from smks_core.src.maya.rigging.xforms import position_to_matrix

from smks_core.src.pymonk.core.exceptions.builders import ExistingTipJointError
from smks_core.src.pymonk.core.exceptions.limb_models import (
    MissingLimbModelAttributeError)
from smks_core.src.pymonk.core.maya.limbs.attributes.limb_attributes import (
    LimbAttribute)
from smks_core.src.pymonk.core.maya.builders.rig_builders.skin_proxy_builder\
    import SkinProxyRigBuilder


class _BaseRibbonRigBuilder(_AbstractNurbsRigBuilder):
    """
    Ribbon Rig builder that creates Ribbon from skin_joints.
    """

    def __init__(self, limb):
        super().__init__(limb)

        self.base_name = self.unique_label
        self._controls = None

        # should the stretch ratio be active (1.0) or not (0.0) by default
        self.default_stretch_blend_value = 0.0

        self.curves = []
        self.follicles = []
        self.constraint_nulls = []
        self.radii = []

        self.periodic = False

        self.u_joints = 1
        self.v_joints = int(self.sections)

        self.use_history = True
        self.naming.core_name = f'{self.unique_label}_ribbon'

        self._skin_proxy_builder = SkinProxyRigBuilder(limb)

    # region Properties
    # ribbon_geometry = item_limb_property(LimbAttribute.RIBBON_GEOMETRY, None)
    # endregion

    # region Public Methods
    @log_build
    def build(self):
        """
        Create an n subdivisions nurbs plane with sticky joints on it.
        """
        # self._pre_build()
        self._tmp_check_display_attributes()
        try:
            self._create_tip_joint()
        except ExistingTipJointError as e:
            LOGGER.warning(str(e))

        self._initialize_parameters()
        self._initialize_limb_system_grp()

        self._create_bend_system_grp()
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

        self._get_length_curve_from_ribbon_geometry()
        self._get_length_attr(self.length_curve)

        self._initialize_attribute(LimbAttribute.STRETCH_AMOUNT)
        self._initialize_attribute(LimbAttribute.VOLUME_PRESERVATION_AMOUNT)

        self._add_volume_preservation(self.limb.follower_skin_joints)
        self._add_skin_proxy()
        pm.select(self.limb_system_grp, replace=True)
        self._attach_ribbon()
        self._update_rest_length()

        self._create_or_update_limb_anim_set(anim_type_attributes=(
        LimbAttribute.BEND_ANIMS, LimbAttribute.BEND_EXTREME_ANIMS,
        LimbAttribute.MICRO_ANIMS))  # self._post_build()

    def skin_geometry(self):
        """Skin Geometry."""
        pm.skinCluster(self.limb.ribbon_geometry, self.limb.leader_skin_joints,
                       tsb=True)
    # endregion

    # region Private Methods
    def _initialize_parameters(self):
        """
        Initializes parameters for the current instance based on the
        configuration.

        This method calculates the ribbon width based on the radius of the
        mid-joint.
        It populates the `radii` list with tuples containing the radius and
        corresponding joint.
        If `add_mid_anims` is True, additional radii are inserted to
        accommodate mid-animations.

        Parameters:
        - None

        Returns:
        - None

        Notes:
        - The ribbon width is set to half of the radius of the mid-joint.
        - The `radii` list is populated with tuples of (radius, joint) for each
        joint.
        - If `add_mid_anims` is True, extra radii are inserted for
        mid-animations.
        - The total number of controls calculated based on the number of
        extended skin joints
          and whether mid-animations are added.
        """
        mid_joint = self.limb.skin_joints[-1]
        add_mid_anims = self.limb.add_mid_anims
        extended_skin_joints = self.limb.extended_skin_joints

        self.ribbon_width = mid_joint.radius.get() * .5
        controllers = extended_skin_joints

        for i, jnt in enumerate(extended_skin_joints):
            radius = jnt.radius.get()
            self.radii.append((radius, jnt))
            if add_mid_anims and i != len(extended_skin_joints) - 1:
                self.radii.append((radius, None))

        if add_mid_anims:
            self.controls = len(controllers) * 2 - 1  # start, mid, end
        else:
            self.controls = len(controllers)

    def _create_loft_surface(self):
        """
        Create a loft surface
        """
        name = self.limb.naming_convention.get_name(self.naming.core_name,
                                                    MayaDgType.LOFT,
                                                    side=self.naming.side)
        ribbon_geometry, loft_node = pm.loft(self.curves, degree=1,
                                                  autoReverse=False, name=name)
        self.connect_single(ribbon_geometry, LimbAttribute.RIBBON_GEOMETRY)

    def _create_nurbs_surface_geometry(self):
        self._create_build_curves()
        self._create_loft_surface()

        system_grp = self.root.system_grp
        bend_system_grp = self.bend_system_grp
        ribbon_geometry = self.limb.ribbon_geometry

        assert system_grp, f'Expected a system_grp, got: {system_grp}.'
        assert ribbon_geometry, (f'Expected a ribbon_geometry, got: '
                                 f'{ribbon_geometry}')
        pm.select(clear=True)
        pm.parent(ribbon_geometry, bend_system_grp)

    def _create_follicles(self):
        """
        Creates follicles on the ribbon geometry for joint deformation.

        This method generates follicles on a NURBS surface (assumed to be the
        ribbon geometry).
        Follicles are placed based on the specified number of U and V joints.

        Parameters:
        - None

        Returns:
        - None

        Notes:
        - Follicles are created and connected to the ribbon geometry for joint
        deformation.
        - The number of U and V joints determines the distribution of follicles
        on the surface.
        - Follicles are stored in the `follicles` list for further reference.
        """
        nurbs_surface = self.limb.ribbon_geometry

        self.follicles = []
        follicles_grp = self._create_group('follicles',
                                           parent=self.bend_system_grp)
        for u in range(self.u_joints):
            u_step = 1.0 / self.u_joints
            for v in range(self.v_joints):
                v_step = 1.0 / self.v_joints
                name = f'{u}_{v}'

                # follicle_transform = self._create_transform(
                #     extra_part=name, parent=follicles_grp)
                follicle_transform = self._create_node(
                        RigDagType.TRANSFORM, extra_part=f'{name}_fol',
                        parent=follicles_grp)
                follicle_shape = self._create_node(MayaShapeType.FOLLICLE,
                                                   extra_part=f'{name}',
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

                u_value = (u_step * .5) + (u * u_step)
                v_value = (v_step * .5) + (v * v_step)
                pm.setAttr(follicle_shape.parameterU, u_value)
                pm.setAttr(follicle_shape .parameterV, v_value)
                self.follicles.append(follicle_transform)

    def _get_length_curve_from_ribbon_geometry(self):
        ind = Indent(0)
        curve_from_surf_node = self._create_node(
            MayaDgType.CURVE_FROM_SURFACE_ISO)
        LOGGER.debug(f'{ind.nt(1)}curve_from_surf_node: '
                     f'{curve_from_surf_node}')
        pm.connectAttr(self.limb.ribbon_geometry.getShape().worldSpace[0],
                       curve_from_surf_node.inputSurface)
        curve_from_surf_node.isoparmDirection.set(1)
        curve_from_surf_node.isoparmValue.set(1)
        self._length_curve = curve_from_surf_node.outputCurve
        return self.length_curve

    def _add_skin_proxy(self):
        """Add Skin Proxy."""
        follower_skin_joints = self.limb.follower_skin_joints
        leader_skin_joints = self.limb.leader_skin_joints

        assert follower_skin_joints, (f'Expected self.follower_skin_joints, '
                                      f'got: {follower_skin_joints}.')
        if not follower_skin_joints:
            LOGGER.error('No follower_joints created yet.')

        assert leader_skin_joints, (f'Expected self.leader_skin_joints, got: '
                                    f'{leader_skin_joints}.')
        amount = len(leader_skin_joints)
        # if amount != 2:
        #     LOGGER.warning(f'Expected 2 leader_skin_joints, got: {amount}.')

        joints_list = list(follower_skin_joints)
        joints_list.insert(0, leader_skin_joints[0])
        joints_list.append(leader_skin_joints[-1])
        super()._add_skin_proxy_on_joints(joints_list)

    # def skin_width_build_curves(self):
    #     """Skin Build Curves."""
    #     for curve, joint in zip(self.curves, self.leader_skin_joints):
    #         pm.skinCluster(curve, joint, tsb=True)

    def _skin_length_build_curves(self, auto=False):
        """Skin Build Curves."""
        for curves in (self.straight_curves, self.curves):
            for curve in curves:
                copy_skin(self.skin_proxy_curve, curve)
                prune_skin_weights(curve, value=0.1)
                if auto:
                    # name = self.limb.naming.get_name(NodeTypes.SKIN_CLUSTER, 'leader_crv')
                    # skin_cluster = pm.skinCluster(curve, leader_joints,
                    #                               tsb=True,
                    #                               bindMethod=0, maximumInfluences=1,
                    #                               obeyMaxInfluences=True, n=name)
                    # self._set_skin_weights(curve)
                    raise NotImplementedError('Please implement first.')

    def _create_anims(self):
        """
        Create Ribbon Controllers for bend, bend_extremes and micro joints.
        """
        self.create_anim_grp()
        if not self.root.anim_grp:
            raise RuntimeError('No anim_grp could be created')

        # for model_attribute in (LimbAttribute.BEND_ANIMS_DISPLAY,
        #                         LimbAttribute.MICRO_ANIMS_DISPLAY):
        #     self.limb.attribute.add(model_attribute)

        follicles = self.follicles
        aim_vector = self.limb.aim_vector
        anim_grp = self.root.anim_grp

        MICRO = 'micro'
        BEND = 'bend'
        methods = {MICRO: self._create_micro_anim,
                   BEND: self._create_bend_anim}

        settings = ((self.limb.follower_skin_joints, (.3,) * 3, MICRO),
                    (self.limb.leader_skin_joints, (.6,) * 3, BEND))
        for joints, scale, label in settings:
            sub_anim_grp = self._create_group(f'{label}_anim', parent=anim_grp)
            extremes = (joints[0], joints[-1])
            for i, joint in enumerate(joints):
                increment = i + 1
                matrix = pm.xform(joint, q=True, ws=True, matrix=True)
                name = f'{label}_{increment}'
                null_name = f'{name}_anim'

                if label == BEND:
                    if joint in extremes:
                        null_pymonk_type = LimbAttribute.BEND_EXTREME_ANIM_NULLS
                        anim_pymonk_type = LimbAttribute.BEND_EXTREME_ANIMS
                    else:
                        null_pymonk_type = LimbAttribute.BEND_ANIM_NULLS
                        anim_pymonk_type = LimbAttribute.BEND_ANIMS
                else:
                    null_pymonk_type = LimbAttribute.MICRO_ANIM_NULLS
                    anim_pymonk_type = LimbAttribute.MICRO_ANIMS

                null = self._create_null(extra_part=null_name,
                                         parent=sub_anim_grp,
                                         matrix=matrix,
                                         pymonk_type=null_pymonk_type)

                method = methods.get(label)
                _scale = [_ * joint.radius.get() for _ in scale]
                controller = method(extra_part=name,
                                    shape_direction=aim_vector,
                                    scale=_scale,
                                    color=self.limb.ik_color,
                                    parent=null,
                                    matrix=matrix,
                                    pymonk_type=anim_pymonk_type)

                # Check controller matrix
                controller_matrix = pm.xform(controller, q=True, ws=True,
                                             matrix=True)
                if not similar_float_lists(controller_matrix, matrix):
                    raise ValueError(f'Expected matrix:\n{matrix}\nfor new '
                                     f'controller {controller}, got:\n'
                                     f'{controller_matrix}')

                if label == MICRO:
                    pm.parentConstraint(follicles[i], null, mo=True)
                    constraint_null = self.constraint_nulls[i]
                    pm.parentConstraint(controller, constraint_null)
                    pm.scaleConstraint(controller, constraint_null)

                else:
                    pm.parentConstraint(controller, joint)
                    pm.scaleConstraint(controller, joint)

    def _create_leader_joint(
            self,
            name: str,
            parent: pm.nt.Transform=None,
            radius: float=1.0,
            matrix: List[float]=MAYA_IDENTITY,
            rotate_order: RotateOrder=RotateOrder.XZY,
            pymonk_type: CustomAttribute=LimbAttribute.LEADER_SKIN_JOINTS):
        return self._create_joint(extra_part=name,
                                  parent=parent,
                                  radius=radius,
                                  matrix=matrix,
                                  rotate_order=rotate_order,
                                  pymonk_type=pymonk_type)

    def _create_follower_joint(
            self,
            name: str,
            parent: pm.nt.Transform=None,
            radius: float=1.0,
            matrix: List[float]=MAYA_IDENTITY,
            rotate_order: RotateOrder=RotateOrder.XZY,
            pymonk_type: CustomAttribute=LimbAttribute.FOLLOWER_SKIN_JOINTS):
        return self._create_joint(extra_part=name,
                                  parent=parent,
                                  radius=radius,
                                  matrix=matrix,
                                  rotate_order=rotate_order,
                                  pymonk_type=pymonk_type)

    def _create_follower_skin_joints(self, width, rotate_order: RotateOrder):
        for i, follicle in enumerate(self.follicles):
            name = f'follower_{str(i + 1)}'
            follicle_position = pm.xform(follicle, q=True, ws=True, t=True)
            LOGGER.debug(f'follicle_position: {follicle_position}')
            matrix = position_to_matrix(follicle_position)
            LOGGER.debug(f'matrix: {matrix}')
            constraint_null = self._create_null(name, parent=follicle,
                                                matrix=matrix,
                                                rotate_order=rotate_order)
            after_matrix = pm.xform(constraint_null, q=True, ws=True,
                                    matrix=True)
            LOGGER.debug(f'after_matrix: {after_matrix}')
            if not all(compare_list_values(matrix, after_matrix)):
                message = (f'Expected matrix 1, got 2: \n1: {matrix}\n2: '
                           f'{after_matrix}.')
                raise RuntimeError(message)

            self.constraint_nulls.append(constraint_null)
            joint = self._create_follower_joint(name,
                                                parent=constraint_null,
                                                radius=width, matrix=matrix,
                                                rotate_order=rotate_order)
            pm.xform(joint, ws=True, ro=(0, 0, 0))
            joint.t.set(lock=True)
            joint.r.set(lock=True)
            joint.s.set(lock=True)
            joint.v.set(False)

    def _create_leader_skin_joints(self, width: float,
                                   rotate_order: RotateOrder):
        """
        TODO - Use width value?
        Args:
            width:

        Returns:
        """
        length = self.limb.length
        controls = self.controls
        aim_vector = self.limb.aim_vector

        # Create leader skin joints
        for i in range(controls):
            pm.select(clear=True)
            # pos = [float(n) * -self.length * .5 for n in self.aim_vector]
            pos = [((-length * .5) + (i * (length / (controls - 1)))) * aim
                   for aim in aim_vector]
            # radius = self.extended_skin_joints[i].radius.get()
            LOGGER.info(f'Getting index {i} / {controls}...')
            radius, jnt = self.radii[i]
            joint = self._create_leader_joint(f'leader_{str(i + 1)}',
                                              parent=self.bend_system_grp,
                                              rotate_order=rotate_order,
                                              radius=radius)
            pm.xform(joint, ws=True, t=pos)

    def _create_joints(self):
        """
        Create follower skin joints (bound to follicles) and then leader
        skin joints.
        """
        width = self.ribbon_width
        guide_joint = str(self.limb.guide_joints[0])
        rotate_order = get_transform_rotate_order(guide_joint)
        self._create_follower_skin_joints(width, rotate_order)
        self._create_leader_skin_joints(width, rotate_order)

    def _attach_mid_anim(self):
        bend_extreme_anims = self.limb.bend_extreme_anims
        bend_anim_nulls = self.limb.bend_anim_nulls
        assert len(bend_anim_nulls) == 1, (f'Expected only 1 bend_anim_null, '
                                           f'got: {bend_anim_nulls}')
        start_anim = bend_extreme_anims[0]
        end_anim = bend_extreme_anims[-1]
        mid_anim_null = bend_anim_nulls[0]
        LOGGER.info(f'Constraining start_anim: {start_anim}, end_anim:'
                    f' {end_anim} > mid_anim_null {mid_anim_null}...')
        pm.parentConstraint(start_anim, end_anim, mid_anim_null, mo=False)

    def _attach_ribbon(self, disable_mid_joint=False):
        """
        Attach a ribbon to leader anim controllers.

        Parameters:
        - disable_mid_joint (bool): If True, the mid joint will be disabled to
        allow mid leader animation to be averaged.

        This method takes a list of joints and attaches a ribbon to the leader
        animations using the provided leader animation nulls and animation
        controllers.

        Note: The length of the 'joints' list should match the length of the
        'leader_anim_nulls' and 'leader_anims' lists.

        """
        joints = [jnt for radius, jnt in self.radii]
        if disable_mid_joint:
            # Disable mid joint to let mid leader anim be averaged
            joints[len(joints) // 2] = None
        assert len(joints) == 3, (f'Expected 3 joints, got {len(joints)}: '
                                  f'{joints}')
        extreme_joints = (joints[0], joints[-1])
        attach_ribbon(extreme_joints, self.bend_extreme_anim_nulls)
        self._attach_mid_anim()

    def _tmp_check_display_attributes(self):
        for attribute_name in (LimbAttribute.BEND_ANIMS_DISPLAY,
                               LimbAttribute.MICRO_ANIMS_DISPLAY):
            try:
                if pm.objExists(self.limb.attribute.get(attribute_name)):
                    raise RuntimeError(f'{self} should not have any '
                                       f'{attribute_name} attribute at this '
                                       f'point.')
            except MissingLimbModelAttributeError as e:
                LOGGER.info(str(e))

    def _update_rest_length(self):
        """
        Set the rest_length's value after the current_length's to avoid
        having stretch situation by default.
        """
        self.rest_length_attr.set(self.current_length_attr.get())
    # endregion
