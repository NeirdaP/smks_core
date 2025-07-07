from abc import abstractmethod
from typing import List, Tuple

import pymel.core as pm
from pymel.core import Attribute
from pymel.core.nodetypes import Transform, BlendShape, Joint

from smks_core.src.logging.constants import SPACE
from smks_core.src.logging.singletons import LOGGER
from smks_core.src.maya.nodes.attributes.custom_attribute import (
    CustomAttribute)
from smks_core.src.maya.nodes.attributes.enums import (MayaAttributeType,
                                                       ExtendedAttributeType)
from smks_core.src.maya.nodes.attributes.get.cmds import (
    get_transform_rotate_order)
from smks_core.src.maya.nodes.dag.nurbs import create_width_curves
from smks_core.src.maya.nodes.dag.shapes.enums import MayaShapeType
from smks_core.src.maya.nodes.deformers.skin_clusters.get.pymel import (
    get_skin_cluster)
from smks_core.src.maya.nodes.xforms.cmds import get_world_matrix
from smks_core.src.maya.nodes.xforms.constants import (MAYA_IDENTITY,
                                                       DEFAULT_SCALE)
from smks_core.src.maya.nodes.xforms.enums import MayaXform, RotateOrder
from smks_core.src.maya.rigging.constants import DEFAULT_TRANSFORM_TYPE
from smks_core.src.maya.rigging.display import AnimTypes, MAYA_RGB_COLORS

from smks_core.src.maya.nodes.dg.enums import MayaDgType
from smks_core.src.maya.nodes.attributes.add import add_attr
from smks_core.src.maya.nodes.attributes.utils import add_model_attribute
from smks_core.src.pymonk.core.maya.limb_hierarchy_tools import (
    get_children_limbs)
from smks_core.src.python.maths.constants import AXES, SIGNS

from smks_core.src.maya.rigging.blendshape_tools import add_input_blendshape
from smks_core.src.maya.rigging.volume_preservation import (
    add_volume_preservation)
from smks_core.src.maya.rigging.script_curve import (
    get_curve_dict_from_transforms)
from smks_core.src.maya.nodes.dag.shapes.nurbs_curves.presets.enums import \
    ShapePreset

from smks_core.src.pymonk.core.enums.pymonk_enum import PymonkEnum

from smks_core.src.pymonk.core.maya.limbs.attributes.limb_attributes import (
    LimbAttribute)
from smks_core.src.pymonk.core.maya.builders.rig_builders._base_rig_builder\
    import _BaseRigBuilder
from smks_core.src.pymonk.core.maya.builders.rig_builders.skin_proxy_builder\
    import SkinProxyRigBuilder
from smks_core.src.python.object_types import check_type


class _AbstractNurbsRigBuilder(_BaseRigBuilder):
    """
    Abstract Nurbs Rig Builder that holds useful methods to create Ribbons or
    IkSpline rigs.
    """
    def __init__(self, limb):
        super().__init__(limb)
        self.allowed_elements.update({
            LimbAttribute.BEND_SYSTEM_GROUPS,
            LimbAttribute.LEADER_SKIN_JOINTS,
            LimbAttribute.FOLLOWER_SKIN_JOINTS,
            LimbAttribute.LEADER_ANIM_NULLS,  # obsolete
            LimbAttribute.LEADER_ANIMS,  # obsolete
            LimbAttribute.BEND_ANIM_NULLS,
            LimbAttribute.BEND_EXTREME_ANIM_NULLS,
            LimbAttribute.BEND_ANIMS,
            LimbAttribute.BEND_EXTREME_ANIMS,
            LimbAttribute.MICRO_ANIMS,
            LimbAttribute.MICRO_ANIM_NULLS,
            LimbAttribute.BEND_ANIMS_DISPLAY,
            LimbAttribute.MICRO_ANIMS_DISPLAY})
        unique_label = self.unique_label

        self.base_name = unique_label
        self._controls = None

        self.line_width = PymonkEnum.FOLLOWER_CONTROLLER_WIDTH

        self._length_curve = None
        # self._length_attr = None

        # self.curves = []
        # self.follicles = []
        # self.constraint_nulls = []
        # self.radii = []

        self.periodic = False
        self._width = 1.0

        # self.u_joints = 1
        # self.v_joints = int(self.sections)

        # self.use_history = True

        self.naming.core_name = f'{unique_label}_nurbs'
        self.limb_labels = ('start', 'mid', 'end')
        self.segment_labels = self.limb_labels

        self._skin_proxy_builder = SkinProxyRigBuilder(limb)

    # region Properties
    @property
    def skin_proxy_builder(self):
        return self._skin_proxy_builder

    @property
    def controls(self):
        return self._controls

    @controls.setter
    def controls(self, controls):
        if controls < 2:
            raise ValueError('controls should be at minimum 2.')
        self._controls = controls

    @property
    def length_curve(self):
        return self._length_curve

    # @property
    # def bend_anims_display_attr(self):
    #     return self.limb.attribute.get(LimbAttribute.BEND_ANIMS_DISPLAY)
    #
    # @property
    # def micro_anims_display_attr(self):
    #     return self.limb.attribute.get(LimbAttribute.MICRO_ANIMS_DISPLAY)

    @property
    def bend_color(self):
        return MAYA_RGB_COLORS[AnimTypes.BEND][self.limb.side]

    @property
    def blend_color(self):
        return MAYA_RGB_COLORS[AnimTypes.BLEND][self.limb.side]

    @property
    def micro_color(self):
        return MAYA_RGB_COLORS[AnimTypes.MICRO][self.limb.side]

    @property
    def default_stretch_blender(self):
        # should the stretch ratio be active (1.0) or not (0.0) by default
        return 1.0

    @property
    def bend_system_grp(self):
        return self.limb.bend_system_grps[-1]

    # @property
    # def length_attr(self):
    #     return self._length_attr

    # endregion

    # region Class Methods
    @classmethod
    def _get_bend_null_pymonk_type(cls, i, ref_items_length):
        return (LimbAttribute.BEND_EXTREME_ANIM_NULLS
                if cls._is_extreme(i, ref_items_length)
                else LimbAttribute.BEND_ANIM_NULLS)
    # endregion

    # region Static Methods
    @staticmethod
    def _is_extreme(i, length):
        assert length > 2, f'Expected a length of at least 3, got: {length}'
        return i == 0 or i == length - 1

    @staticmethod
    def _set_skin_weights(curve):
        """
        Set skinWeights of the given curve based on the actual distance
        between CV and the two nearest joints.
        Args:
            curve:
        """
        # get the number of CVs in the curve
        num_cvs = curve.numCVs()
        skin_cluster = get_skin_cluster(curve)
        # loop through each CV and print its position
        for i in range(num_cvs):
            cv_pos = curve.getCV(i)
            print(f"CV {i}: {cv_pos}")
    # endregion

    # region Public Methods
    def create_anim_grp(self):
        parent = self._get_best_bend_anim_grp_parent()
        anim_grp = self._create_group('anim', parent=parent)
        self.connect_single(anim_grp, LimbAttribute.ANIM_GRP)
    # endregion

    # region Public Methods
    @abstractmethod
    def build(self):
        pass
    # endregion

    # region Private Methods
    def _get_labels_from_cvs_amount(self, cvs_amount):
        cv_labels = list(self.segment_labels)
        if cvs_amount == 3:
            cv_labels.insert(-1, 'mid')
            return cv_labels
        elif cvs_amount == 4:
            # use self.segment_labels[1] twice (e.g. 'elbow', 'knee', 'mid')
            start, end = cv_labels
            cv_labels.insert(1, f'{start}_tangent')
            cv_labels.insert(-1, f'{end}_tangent')
            return cv_labels
        elif cvs_amount == 5:
            cv_labels = list(self.limb_labels)
            start, mid, end = cv_labels
            cv_labels.insert(1, f'{start}_tangent')
            cv_labels.insert(-1, f'{end}_tangent')
            return cv_labels
        raise RuntimeError(f'Unexpected cvs_amount: {cvs_amount}.')
        # extreme = self._is_extreme(i, ref_items_length)
        # if extreme and i: prefix = 'end'
        # elif extreme and i == 0: prefix = 'start'
        # else: prefix = 'mid'
        # suffix = f'{i + 1}' if ref_items_length > 3 else ''
        # return f'{prefix}{suffix}'

    def _create_bend_system_grp(self):
        """
        Create a self._bend_system_grp that will receive all necessary
        attribute to modify the bend settings.
        """
        self._initialize_limb_system_grp()
        amount = len(self.limb.bend_system_grps)
        bend_system_grp = self._create_group(
                'bend_system', parent=self.root_system_grp,
                pymonk_type=LimbAttribute.BEND_SYSTEM_GROUPS)
        if len(self.limb.bend_system_grps) == amount:
            raise RuntimeError('No new bend_system_grp were created.')
        assert f'{bend_system_grp}' == f'{self.bend_system_grp}', (
            f'Expected bend_system_grp: {bend_system_grp}, got: '
            f'{self.bend_system_grp}.')

    def _add_attr(self, *args, **kwargs) -> Attribute:
        """
        Add a new attribute to self.limb_system_grp
        Args:
            *args:
            **kwargs:

        Returns:
            Newly added attribute Pymel instance.
        """
        bend_system_grp = self.bend_system_grp
        assert bend_system_grp, (f'Expected a bend_system_grp, got: '
                                 f'{bend_system_grp}.')
        return add_attr(bend_system_grp, *args, **kwargs)

    def _create_width_curves(self):
        """
        DEPRECATED - Create width curves (at each desired control point)
        """
        split_guides = self.limb.split_guides

        self.curves = create_width_curves(split_amount=len(split_guides),
                                          length=self.limb.length,
                                          width=self._width,
                                          base_name=self.base_name,
                                          aim_vector=self.limb.aim_vector,
                                          parent=self.bend_system_grp)

    def _create_curve(self, *args, pymonk_type=LimbAttribute.SYSTEM_NODES,
                      **kwargs):
        return super()._create_curve(*args, pymonk_type=pymonk_type, **kwargs)

    def _get_degree_to_cvs_amount(self, degree: int) -> int:
        """
        Args:
            degree: 3 for cubic

        Returns:
            Amount of points based on controls and given degree.
        """
        if degree != 3:
            raise NotImplementedError('Non-cubic curves are not supported.')
        return (self.controls * degree) - 2

    def _create_length_curves(self, input_name: str='',
                              degree: int=1) -> List[Transform]:
        """
        Create in and out length curves based on given degree and input_name.
        Args:
            input_name: optional name. Default is ''
            degree: optional degree value. 1 for linear, 3 for cubic.
            Defaults to 1.

        Returns:
            List of curve transforms
        """
        width = self._width  # width of each split
        length = self.limb.length  # length of each split
        aim_vector = self.limb.aim_vector
        # up_vector = perpendicular_vector(aim_vector, self.up_vector)
        up_vector = self.limb.up_vector
        controls = self.controls
        LOGGER.info(f'degree: {degree}')
        if degree == 1:
            points_amount = int(controls)
        elif degree == 3:
            # points_amount = int(controls) + 2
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
                LOGGER.info(f'{SPACE}- {j} {point}')
                points.append(point)
            # Print the list of all 2D points
            LOGGER.info(f'points {len(points)}: ')
            for point in points:
                LOGGER.info(f'{SPACE}- {point}')
            curve = self._create_curve(name=name, degree=degree,
                                       periodic=self.periodic, **{'p': points})
            pm.parent(curve, self.bend_system_grp)
            curves.append(curve)
        return curves

    def _create_build_curves(self):
        """
        Create NurbsCurves that will help creating a NurbsSurface with a loft.
        """
        # self._create_width_curves()
        self.straight_curves = self._create_length_curves('straight_low',
                                                          degree=1)
        LOGGER.info('Creating final length curves...')
        self.curves = self._create_length_curves('', degree=3)

    def _get_half_stretch_ratio_attr(self, curve_info_node,
                                     half=0) -> Attribute:
        """
        Add a half stretch ratio system to calculate the stretch & squash
        ratio on required half of a NurbsCurve.
        Args:
            curve_info_node:
            half:

        Returns:
            stretch_ratio attribute
        """
        length_curve = self.length_curve
        assert length_curve is not None, f'Expected a length_curve, got: ' \
                                         f'{length_curve} of type: ' \
                                         f'{type(length_curve)}.'
        # get upper/lower stretch amounts
        num_cvs = pm.getAttr(f'{curve_info_node}.controlPoints', size=True)

        half_name = ('start', 'end')[half]
        arclen = self._create_node(MayaDgType.ARC_LENGTH_DIMENSION,
                                   extra_part=half_name,
                                   parent=self.bend_system_grp)
        # arclen.uParamValue.set((num_cvs - 1) * .5)
        pm.setAttr(f'{arclen}.uParamValue', (num_cvs - 1) * .5)

        if half:
            # reverseCurve if in end mode (half = 1)
            reverse_curve = self._create_node(
                    MayaDgType.REVERSE_CURVE,
                    extra_part=f'{self.base_name}_{half_name[half]}')
            pm.connectAttr(length_curve,
                           reverse_curve.inputCurve)
            signed_curve = reverse_curve.outputCurve
        else:
            # use given curve_from_surf as curve for start mode (half = 0)
            signed_curve = length_curve

        pm.connectAttr(signed_curve, arclen.nurbsGeometry)

        # divide arcLength value to compare them
        stretch_ratio_md = self._create_node(
                MayaDgType.MULTIPLY_DIVIDE,
                extra_part=f'{half_name}_stretch_ratio')
        stretch_ratio_md.operation.set(2)
        pm.connectAttr(arclen.arcLength, stretch_ratio_md.input1X)
        stretch_ratio_md.input2X.set(arclen.arcLength.get())

        return stretch_ratio_md.outputX

    def _create_micro_anim(self, extra_part: str,
                           side=None,
                           shape_preset=ShapePreset.SPHERE,
                           scale: Tuple[float, float, float]=DEFAULT_SCALE,
                           color: Tuple[float, float, float]=None,
                           line_width: float = PymonkEnum.CONTROLLER_WIDTH,
                           shape_direction: Tuple[int, int, int]=None,
                           parent: Transform=None,
                           parent_anim: Transform=None,
                           matrix: List[float]=MAYA_IDENTITY,
                           level_of_detail: int=3,
                           rotate_order: RotateOrder=RotateOrder.XYZ,
                           pymonk_type=LimbAttribute.MICRO_ANIMS):
        if color:
            LOGGER.warning('provided color will be ignored and overridden by '
                           f'self.micro_color: {self.micro_color}')
        if line_width:
            LOGGER.warning('provided line_width will be ignored and '
                           f'overridden by self.line_width: {self.line_width}')
        micro_anim = self._create_anim(extra_part=extra_part,
                                       side=side,
                                       shape_preset=shape_preset,
                                       scale=scale,
                                       shape_direction=shape_direction,
                                       color=self.micro_color,
                                       line_width=self.line_width,
                                       parent=parent,
                                       parent_anim=parent_anim,
                                       matrix=matrix,
                                       level_of_detail=level_of_detail,
                                       rotate_order=rotate_order,
                                       always_on_top=True,
                                       pymonk_type=pymonk_type)
        # pm.connectAttr(self.micro_anims_display_attr, micro_anim.lodVisibility)

        return micro_anim

    def _create_bend_anim(self, extra_part: str,
                          shape_preset=ShapePreset.OCTAGON,
                          scale: tuple = DEFAULT_SCALE,
                          color=None,
                          line_width: float=PymonkEnum.CONTROLLER_WIDTH,
                          parent: Transform = None,
                          parent_controller: Transform = None,
                          matrix: List[float] = MAYA_IDENTITY,
                          transform_type: MayaXform = DEFAULT_TRANSFORM_TYPE,
                          shape_direction: Tuple[int, int, int] = None,
                          pymonk_type=LimbAttribute.BEND_EXTREME_ANIMS,
                          level_of_detail: int=2,
                          rotate_order: RotateOrder=RotateOrder.XYZ):
        if color:
            LOGGER.warning('provided color will be ignored and overridden by '
                           f'self.micro_color: {self.micro_color}')
        if line_width:
            LOGGER.warning('provided line_width will be ignored and '
                           f'overridden by self.line_width: {self.line_width}')
        bend_anim = self._create_anim(extra_part=extra_part,
                                      shape_preset=shape_preset,
                                      scale=scale,
                                      color=self.bend_color,
                                      line_width=self.line_width,
                                      parent=parent,
                                      parent_anim=parent_controller,
                                      matrix=matrix,
                                      transform_type=transform_type,
                                      shape_direction=shape_direction,
                                      pymonk_type=pymonk_type,
                                      level_of_detail=level_of_detail,
                                      rotate_order=rotate_order,
                                      always_on_top=True)
        # pm.connectAttr(self.micro_anims_display_attr, bend_anim.lodVisibility)
        return bend_anim

    def _get_tangent_value_attr(self, length: float, bend_attr: Attribute,
                                end: bool, signs=SIGNS) -> Attribute:
        """
        Get the translation value attribute to connect in the tangent nulls
        to increase/decrease stretch.
        Args:
            length: total length of the bend segment (shoulder to elbow)
            bend_attr: Double attribute that should drive the
            amount from 0 to 1
            end: determines the direction (1, -1) 0 for start, 1 for end.

        Returns:
            double attribute that drives the leader_anim_null's translation
            to stretch/shrink the ik spline tangents.

        """
        sign = signs[end]
        name = ('start', 'end')[end]
        abs_aim_axis_name = self.limb.abs_aim_axis_name
        LOGGER.info(f'AXES: {AXES}')
        LOGGER.info(f'abs_aim_axis_name: {abs_aim_axis_name}')
        aim_axis_index = AXES.index(abs_aim_axis_name)
        aim_sign = self.limb.aim_vector[aim_axis_index]
        final_sign = sign * aim_sign
        label = self.segment_labels[end]
        mdl = self._create_node(MayaDgType.MULT_DOUBLE_LINEAR,
                                extra_part=f'{label}_tangent')
        if isinstance(length, Attribute):
            pm.connectAttr(length, mdl.input1)
        else:
            mdl.input1.set(length)

        if isinstance(bend_attr, Attribute):
            signed_attr = self._get_mult_double_attr(
                    bend_attr, final_sign,
                    extra_part=f'{name}_tangent_offset_sign')
            pm.connectAttr(signed_attr, mdl.input2)
        else:
            mdl.input1.set(bend_attr * final_sign)
        return mdl.output

    def _create_bend_anims_from_nulls(
            self, nulls, radii, scale_factor=1,
            shape_preset: ShapePreset=ShapePreset.SPHERE):
        """
        Create anim controllers from given nulls
        Args:
            nulls (tuple, list): list of nulls
            scale float: scale value for the controller's shape.
            radii ((float, float, ...), [float, float, ...]):
            shape_preset (str): shape preset type (default is CIRCLE from
        ShapePresets).

        Returns (list): list of created controllers

        """
        check_type(radii, (tuple, list), 'radii')
        check_type(scale_factor, (int, float), 'scale_factor')
        check_type(shape_preset, ShapePreset, 'shape_preset')

        nulls_amount = len(nulls)
        radii_amount = len(radii)
        if not nulls_amount == radii_amount:
            raise ValueError('Expected as many nulls as radii values, '
                             f'got: {nulls_amount} {radii_amount}')

        labels = self._get_labels_from_cvs_amount(len(nulls))
        aim_vector = self.limb.aim_vector
        leader_anims = {}
        for i, (null, radius) in enumerate(zip(nulls, radii)):
            if i and i < len(nulls) - 1:
                null_str = str(null)
                leader_anim = self._create_bend_anim(
                        extra_part=labels[i],
                        parent=null,
                        shape_direction=aim_vector,
                        shape_preset=shape_preset,
                        scale=(radius * scale_factor,) * 3,
                        matrix=get_world_matrix(null_str),
                        pymonk_type=LimbAttribute.BEND_EXTREME_ANIMS,
                        level_of_detail=3,
                        rotate_order=get_transform_rotate_order(null_str))
                leader_anims[null] = leader_anim
        return leader_anims

    def _create_micro_anims_from_nulls(
            self, nulls: List[Transform],
            scale_factor: float,
            radius: float,
            shape_preset: ShapePreset=ShapePreset.FOCUS) -> List[Transform]:
        """
        Create anim controllers from given nulls
        Args:
            nulls: list of nulls
            scale_factor: 3-dimensional scale value for the controller's shape.
            radius:
            shape_preset: shape preset type (default is CIRCLE from
            ShapePresets).

        Returns:
            list of created controllers
        """
        aim_vector = self.limb.aim_vector
        anims = []
        for i, null in enumerate(nulls):
            null_str = str(null)
            leader_anim = self._create_micro_anim(
                extra_part=f'micro_{i + 1}',
                parent=null,
                shape_direction=aim_vector,
                shape_preset=shape_preset,
                scale=(scale_factor * radius, ) * 3,
                rotate_order=get_transform_rotate_order(null_str),
                matrix=get_world_matrix(null_str))
            anims.append(leader_anim)
        return anims

    def _get_length_attr(self, length_curve):
        # length_curve = self.length_curve
        assert length_curve is not None, f'Expected a length_curve, got: ' \
                                         f'{length_curve} of type: ' \
                                         f'{type(length_curve)}'

        curve_info_node = self._create_node(MayaDgType.CURVE_INFO)

        pm.connectAttr(length_curve, curve_info_node.inputCurve)

        current_length = curve_info_node.arcLength.get()

        self._add_attr('separator', ln='length_info', nn='[LENGTH INFO]')
        rest_length_attr = self._add_attr('double', 'rest_length',
                                          dv=current_length)
        assert rest_length_attr.get() > 0, 'Rest Length should not be equal ' \
                                           'to 0 to avoid divisions y 0.'
        # rest_length_attr.set(current_length)
        attr_model = LimbAttribute.CURRENT_LENGTH
        attr_model.dv = current_length
        # current_length_attr = self._add_attr('double', 'current_length',
        #                                      dv=current_length)
        current_length_attr = add_model_attribute(f'{self.bend_system_grp}',
                                                        attr_model)

        # self._add_attr('separator', ln='stretch_info', nn='[STRETCH INFO]')
        # stretch_ratio_attr = self._add_attr('double', 'stretch_ratio', dv=1.0)
        # mass_comp_attr = self._add_attr('double', 'mass_compensation', dv=1.0)

        # for i in range(2):
        #     half_stretch_ratio_attr = self._get_half_stretch_ratio_attr(
        #         curve_info_node, half=i)

        # self._length_attr = curve_info_node.arcLength
        pm.connectAttr(curve_info_node.arcLength, current_length_attr)
        self.current_length_attr = current_length_attr
        self.rest_length_attr = rest_length_attr

    def _get_mass_comp_destination_attr(self, joint, axis):
        """
        Retrieves the destination attribute for mass compensation on the
        specified joint and axis.

        Args:
            joint (pm.Joint): The joint instance.
            axis (str): The axis name (e.g., 'x', 'y', 'z') for which mass
            compensation is needed.

        Returns:
            str: The destination attribute representing the final result of
            mass compensation.
        """
        destination = f'{joint}.s{axis}'
        connections = set(pm.listConnections(destination, p=True))
        if connections:
            for i, connection in enumerate(connections):
                name = f'{joint}{i + 1}_scale{axis}_mass_comp'
                mult = self._create_node(MayaDgType.MULT_DOUBLE_LINEAR,
                                         extra_part=name)
                pm.connectAttr(connection, mult.input1)
                pm.connectAttr(mult.output, destination, force=True)
                destination = mult.input2
        return destination

    # def _get_stretch_ratio_attr(self, global_scaled_length_attr):
    #     """
    #     Divide current length by global_scaled length attr and result the
    #     result as a stretch_ratio attr.
    #     Args:
    #         global_scaled_length_attr (pm.Attribute): full length attribute.
    #
    #     Returns:
    #
    #     """
    #     # divide to get stretch ratio
    #     stretch_ratio_md = self._create_node(NodeTypes.MULTIPLY_DIVIDE,
    #                                          extra_part='stretch_ratio')
    #     stretch_ratio_md.operation.set(2)
    #     pm.connectAttr(self.current_length_attr, stretch_ratio_md.input1X)
    #     pm.connectAttr(global_scaled_length_attr, stretch_ratio_md.input2X)
    #     return stretch_ratio_md.outputX

    def _add_volume_preservation(self, follower_skin_joints: List[Joint]):
        """
        Args:
            follower_skin_joints: list of follower skin joints (follower
        of the bend deformation system)

        Returns:

        """
        check_type(self.current_length_attr, Attribute)

        # Add attributes
        name = 'stretch_info'
        self._add_attr(ExtendedAttributeType.SEPARATOR, ln=name,
                       nn=f'[{name}.upper()]')
        system_stretch_ratio_attr = self._add_attr(MayaAttributeType.DOUBLE,
                                                   'stretch_ratio', dv=1.0)
        system_mass_comp_attr = self._add_attr(MayaAttributeType.DOUBLE,
                                               'mass_compensation', dv=1.0)

        global_scaled_length_attr = self._get_mult_double_attr(
            self.rest_length_attr, self.root.global_scale_attr,
            extra_part='global_scaled_length')

        stretch_ratio_attr = self._get_stretch_ratio_attr(
            self.current_length_attr, global_scaled_length_attr)
        pm.connectAttr(stretch_ratio_attr, system_stretch_ratio_attr)

        system_stretch_ratio_attr_name = str(system_stretch_ratio_attr)
        mass_comp_output = add_volume_preservation(
                system_stretch_ratio_attr_name, core_name=self.base_name,
                side=self.side)
        pm.connectAttr(mass_comp_output, system_mass_comp_attr)

        optional_stretch_ratio_attr = self._get_optional_stretch_ratio_attr(
            system_stretch_ratio_attr, blender=self.default_stretch_blender)
        optional_mass_comp_attr = self._get_optional_mass_comp_attr(
            system_mass_comp_attr)

        for joint in follower_skin_joints:
            for axis in AXES:
                source = optional_mass_comp_attr
                if axis == self.limb.abs_aim_axis_name:
                    source = optional_stretch_ratio_attr
                destination = self._get_mass_comp_destination_attr(joint, axis)
                pm.connectAttr(source, destination)

    def _add_skin_proxy_on_joints(self, joints_list):
        """Add Skin Proxy on given joints."""
        self.skin_proxy_builder.items = joints_list
        self.skin_proxy_builder.name = self.limb.unique_label
        self.skin_proxy_builder.build()

    def _create_skin_proxy_curve(self):
        joints = self.limb.leader_skin_joints

        curve_kwargs = get_curve_dict_from_transforms(joints)
        self.skin_proxy_curve = self._create_curve(name='skin_proxy',
                                                   periodic=False,
                                                   **curve_kwargs)
        skin_cluster = pm.skinCluster(self.skin_proxy_curve, joints, tsb=True,
                                      bindMethod=0, maximumInfluences=1,
                                      obeyMaxInfluences=True,
                                      n=f'{self.skin_proxy_curve}_skinCluster')
        pm.parent(self.skin_proxy_curve, self.bend_system_grp)
        pm.skinCluster(skin_cluster, edit=True, maximumInfluences=2)

    def _create_bend_anim_null(
            self, extra_part: str, parent: Transform=None,
            matrix: List[float]=MAYA_IDENTITY,
            rotate_order: RotateOrder=RotateOrder.XYZ,
            pymonk_type: CustomAttribute=LimbAttribute.SYSTEM_NODES) -> Transform:
        """
        Create a null of given pymonk_type
        Args:
            extra_part:
            parent:
            matrix:
            pymonk_type:

        Returns:
            Null transform node
        """
        assert pymonk_type in (LimbAttribute.BEND_ANIM_NULLS,
                               LimbAttribute.BEND_EXTREME_ANIM_NULLS)
        # null = self._create_null(*args, pymonk_type=pymonk_type, **kwargs)
        null = self._create_null(extra_part=extra_part, parent=parent,
                                 matrix=matrix,
                                 rotate_order=rotate_order,
                                 pymonk_type=pymonk_type)
        return null

    def _rebuild_straight_curves(self, degree=3):
        for i, curve in enumerate(self.straight_curves):
            particle = 'out' if i else 'in'
            name = f'straight_{particle}'
            shape = self._create_node(MayaShapeType.NURBS_CURVE,
                                      extra_part=name,
                                      parent=self.bend_system_grp)
            rebuild_node = self._create_node(MayaDgType.REBUILD_CURVE,
                                             extra_part=name)
            pm.connectAttr(curve.getShape().worldSpace[0],
                           rebuild_node.inputCurve)
            LOGGER.info(f'Getting {shape} spans from degree: {degree}...')
            cvs_amount = self._get_degree_to_cvs_amount(3) - 1
            # TODO - Fix later if more than 3 controls needed.
            spans = cvs_amount - degree + 1
            LOGGER.info(f'Rebuilding {shape} with {spans} spans...')
            rebuild_node.spans.set(spans)
            rebuild_node.degree.set(degree)
            rebuild_node.rebuildType.set(0)
            rebuild_node.keepEndPoints.set(1)
            rebuild_node.keepTangents.set(1)
            rebuild_node.keepRange.set(1)
            pm.connectAttr(rebuild_node.outputCurve, shape.create)
            transform = shape.getTransform()
            pm.parent(transform, self.bend_system_grp)
            self.straight_curves[i] = transform

    def _blendshape_curves(self) -> List[BlendShape]:
        """
        Create a blendShape node to deform main_crv to follow straight_crv
        and/or round_crv.
        Returns:

        """
        naming_convention = self.limb.naming_convention
        blend_shape_nodes = []
        for curves in zip(self.straight_curves, self.curves):
            LOGGER.info(f'curves: {curves}')
            node = add_input_blendshape(*curves, front_of_chain=False,
                                        prefix='', topology_check=True,
                                        naming_convention=naming_convention,
                                        blendshape_weight=0)
            blend_shape_nodes.append(node)
        return blend_shape_nodes

    def _get_cog_limb_from_root(self):
        """
        TODO - Fix this if any other limb than cog appears to be a root child.
        Returns:
            return the cog limb, assuming root hase only one child and that
            is the cog.
        """
        root_children = get_children_limbs(self.root)
        children_amount = len(root_children)
        assert children_amount == 1, (f'Expected only 1 child to {self.root}, '
                                      f'got: {children_amount}.')
        return root_children[0]

    def _get_best_bend_anim_grp_parent(self):
        """
        Return the best controller to parent the bend anim groups to. This
        fixes the global scale issue occurring when those groups were parented
        to global anim grp: self.anim_grp.
        Returns:
            best controller to parent the bend anim groups to and have
        the global scale behaving normally on ribbons and ikSpine rigged limbs.
        """
        # parent = self.global_anim_grp
        # parent = self.anim_grp
        # parent = self.root.fk_anims[0]
        cog_limb = self._get_cog_limb_from_root()
        return cog_limb.fk_anims[0]
    # endregion
