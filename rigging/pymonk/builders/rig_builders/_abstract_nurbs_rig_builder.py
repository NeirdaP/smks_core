from abc import abstractmethod

import pymel.core as pm

from smks_core.logging import LOGGER, SPACE, Indent
from smks_core.rigging.display import AnimTypes, MAYA_RGB_COLORS

from smks_core.utils.maya.node_types import NodeTypes
from smks_core.utils.maya.attributes import add_attr
from smks_core.utils.maya.axes import AXES, get_axis_from_vector
from smks_core.utils.maya.display import set_color
from smks_core.utils.maya.skinning.get import get_skin_cluster

from smks_core.rigging.blendshape_tools import add_input_blendshape
from smks_core.rigging.mass_conservation import add_mass_conservation
from smks_core.rigging.script_curve import get_curve_dict_from_transforms
from smks_core.rigging.shapes_lib import ShapePresets

from smks_core.rigging.pymonk.settings.pymonk_enum import PymonkEnum
from smks_core.rigging.pymonk.limbs.maya_limbs.pymel_limbs.\
    pymel_limb_properties import item_limb_property
from smks_core.rigging.pymonk.limbs.maya_limbs.model.model_attributes import (
    AttributesEnum as Ae)
from smks_core.rigging.pymonk.builders.rig_builders._base_rig_builder import (
    _BaseRigBuilder)
from smks_core.rigging.pymonk.builders.rig_builders.skin_proxy_builder import (
    SkinProxyBuilder)


class _AbstractNurbsRigBuilder(_BaseRigBuilder):
    """
    Abstract Nurbs Rig Builder that holds useful methods to create Ribbons or
    IkSpline rigs.
    """
    @staticmethod
    def _is_extreme(i, length):
        assert length > 2, f'Expected a length of at least 3, got: {length}'
        return i == 0 or i == length - 1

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

    @classmethod
    def _get_bend_null_pymonk_type(cls, i, ref_items_length):
        return (Ae.BEND_EXTREME_ANIM_NULLS
                if cls._is_extreme(i, ref_items_length)
                else Ae.BEND_ANIM_NULLS)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._DELETE_ATTRIBUTES.update({Ae.BEND_SYSTEM_GROUPS,
                                        Ae.LEADER_SKIN_JOINTS,
                                        Ae.FOLLOWER_SKIN_JOINTS,
                                        Ae.LEADER_ANIM_NULLS,  # obsolete
                                        Ae.LEADER_ANIMS,  # obsolete
                                        Ae.BEND_ANIM_NULLS,
                                        Ae.BEND_EXTREME_ANIM_NULLS,
                                        Ae.BEND_ANIMS,
                                        Ae.BEND_EXTREME_ANIMS,
                                        Ae.MICRO_ANIMS,
                                        Ae.MICRO_ANIM_NULLS,
                                        Ae.BEND_ANIMS_DISPLAY,
                                        Ae.MICRO_ANIMS_DISPLAY})

        self.base_name = self.label
        self._controls = None

        self.line_width = PymonkEnum.FOLLOWER_CONTROLLER_WIDTH

        self._length_curve = None
        # self._length_attr = None

        # self.curves = []
        # self.follicles = []
        # self.constraint_nulls = []
        # self.radii = []

        self.periodic = False
        self.width = 1.0

        # self.u_joints = 1
        # self.v_joints = int(self.sections)

        # self.use_history = True
        self.name_args['core_name'] = f'{self.label}_nurbs'
        self.limb_labels = ('start', 'mid', 'end')
        self.segment_labels = self.limb_labels

        self._skin_proxy_builder = SkinProxyBuilder(*args, **kwargs)
        self.optional_mass_comp_node = None

    # Properties for items to be created
    anim_grp = item_limb_property(Ae.ANIM_GRP, None)

    @property
    def sections(self):
        return self.get_attribute_value(Ae.SECTIONS)

    @property
    def add_mid_anims(self):
        return self.get_attribute_value(Ae.ADD_MID_ANIMS)

    @property
    def skin_proxy_builder(self):
        return self._skin_proxy_builder

    @property
    def leader_skin_joints(self):
        return self.get_elements(Ae.LEADER_SKIN_JOINTS)

    @property
    def follower_skin_joints(self):
        return self.get_elements(Ae.FOLLOWER_SKIN_JOINTS)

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
    def length_curve(self):
        return self._length_curve

    @property
    def bend_anims_display_attr(self):
        return self.get_attribute(Ae.BEND_ANIMS_DISPLAY)

    @property
    def micro_anims_display_attr(self):
        return self.get_attribute(Ae.MICRO_ANIMS_DISPLAY)

    @property
    def bend_color(self):
        return MAYA_RGB_COLORS[AnimTypes.BEND][self.side]

    @property
    def blend_color(self):
        return MAYA_RGB_COLORS[AnimTypes.BLEND][self.side]

    @property
    def micro_color(self):
        return MAYA_RGB_COLORS[AnimTypes.MICRO][self.side]

    @property
    def default_stretch_blender(self):
        # should the stretch ratio be active (1.0) or not (0.0) by default
        return 1.0

    # @property
    # def length_attr(self):
    #     return self._length_attr

    def create_anim_grp(self):
        parent = self._get_best_bend_anim_grp_parent()
        return self._create_group('anim', parent=parent)

    def _create_system_grp(self):
        self.system_grp = self._create_group('system',
                                             parent=self.global_system_grp)
        if not self.system_grp:
            raise RuntimeError('No system_grp were created.')

    def _create_bend_system_grp(self):
        """
        Create a self.bend_system_grp that will receive all necessary attribute
        to modify the bend settings.
        """
        if not self.system_grp:
            self._create_system_grp()
        self.bend_system_grp = self._create_group(
            'bend_system', parent=self.system_grp,
            pymonk_type=Ae.BEND_SYSTEM_GROUPS)
        if not self.bend_system_grp:
            raise RuntimeError('No bend_system_grp were created.')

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
        assert self.bend_system_grp, f'Expected a bend_system_grp, got: ' \
                                     f'{self.bend_system_grp}'
        return add_attr(self.bend_system_grp, *args, **kwargs)

    def _create_width_curves(self):
        """
        DEPRECATED - Create width curves (at each desired control point)
        """
        self.curves = []
        for i in range(self.split_guides):
            offset = -self.length * .5 + (
                        (self.length / (self.split_guides - 1)) * i)
            curve = pm.curve(
                d=1,
                p=[(0, 0, self.width * .5),
                   (0, 0, -self.width * .5)],
                k=[0, 1],
                name='_'.join([self.base_name, str(i), 'build', 'crv']))
            position = [a * offset for a in self.aim_vector]
            pm.xform(curve, ws=True, t=position)
            self.curves.append(curve)
        pm.parent(self.curves, self.bend_system_grp)

    def _create_curve(self, *args, pymonk_type=Ae.SYSTEM_NODES,
                      **kwargs):
        return super()._create_curve(*args, pymonk_type=pymonk_type, **kwargs)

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
        Create in and out length curves based on given degree and input_name.
        :param input_name: optional name. Default is ''
        :type input_name: str
        :param degree: optional degree value. 1 for linear, 3 for cubic.
        Default is 1
        :type degree: int
        :return: list of curve transforms
        :rtype: list
        """
        width = self.width  # width of each split
        length = self.length  # length of each split
        aim_vector = self.aim_vector
        # up_vector = perpendicular_vector(aim_vector, self.up_vector)
        up_vector = self.up_vector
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

    def _get_half_stretch_ratio_attr(self, curve_info_node, half=0):
        """
        Add a half stretch ratio system to calculate the stretch & squash
        ratio on required half of a NurbsCurve.
        :return: stretch_ratio attribute
        """
        length_curve = self.length_curve
        assert length_curve is not None, f'Expected a length_curve, got: ' \
                                         f'{length_curve} of type: ' \
                                         f'{type(length_curve)}.'
        # get upper/lower stretch amounts
        num_cvs = pm.getAttr(f'{curve_info_node}.controlPoints', size=True)

        half_name = ('start', 'end')[half]
        arclen = self._create_node('arcLengthDimension', extra_part=half_name,
                                   parent=self.bend_system_grp)
        # arclen.uParamValue.set((num_cvs - 1) * .5)
        pm.setAttr(f'{arclen}.uParamValue', (num_cvs - 1) * .5)

        if half:
            # reverseCurve if in end mode (half = 1)
            reverse_curve = self._create_node(
                'reverseCurve', extra_part=f'{self.base_name}_'
                                           f'{half_name[half]}')
            pm.connectAttr(length_curve,
                           reverse_curve.inputCurve)
            signed_curve = reverse_curve.outputCurve
        else:
            # use given curve_from_surf as curve for start mode (half = 0)
            signed_curve = length_curve

        pm.connectAttr(signed_curve, arclen.nurbsGeometry)

        # divide arcLength value to compare them
        stretch_ratio_md = self._create_node(
            'multiplyDivide', extra_part=f'{half_name}_stretch_ratio')
        stretch_ratio_md.operation.set(2)
        pm.connectAttr(arclen.arcLength, stretch_ratio_md.input1X)
        stretch_ratio_md.input2X.set(arclen.arcLength.get())

        return stretch_ratio_md.outputX

    def _create_micro_anim(self, *args,
                           shape_preset=ShapePresets.OCTAGON,
                           pymonk_type=Ae.MICRO_ANIMS,
                           **kwargs):
        micro_anim = self._create_anim(*args, line_width=self.line_width,
                                          pymonk_type=pymonk_type, **kwargs)
        # set_color(micro_anim, self.bend_color)
        self._set_anim_color(micro_anim, self.micro_color)
        pm.connectAttr(self.micro_anims_display_attr, micro_anim.lodVisibility)
        return micro_anim

    def _create_bend_anim(self, *args, pymonk_type=Ae.BEND_EXTREME_ANIMS,
                          shape_preset=ShapePresets.OCTAGON,
                          **kwargs):
        bend_anim = self._create_anim(*args, line_width=self.line_width,
                                      shape_preset=shape_preset,
                                      pymonk_type=pymonk_type, **kwargs)
        # set_color(bend_anim, self.bend_color)
        self._set_anim_color(bend_anim, self.bend_color)
        pm.connectAttr(self.micro_anims_display_attr, bend_anim.lodVisibility)
        return bend_anim

    def _get_tangent_value_attr(self, length, bend_attr, end, signs=(1, -1)):
        """
        Get the translation value attribute to connect in the tangent nulls
        to increase/decrease stretch.
        Args:
            length (float): total length of the bend segment (shoulder to elbow)
            bend_attr (pm.nt.Attribute): Double attribute that should drive the
            amount from 0 to 1
            end (bool): determines the direction (1, -1) 0 for start, 1 for end.

        Returns (pm.nt.Attribute): double attribute that drives the
        leader_anim_null's translation to stretch/shrink the ik spline tangents.

        """
        sign = signs[end]
        name = ('start', 'end')[end]
        abs_aim_vector_name = self.abs_aim_vector_name
        LOGGER.info(f'abs_aim_vector_name: {abs_aim_vector_name}')
        LOGGER.info(f'AXES: {AXES}')
        aim_axis_index = AXES.index(abs_aim_vector_name)
        LOGGER.info(f'aim_axis_index: {aim_axis_index}')
        aim_sign = self.aim_vector[aim_axis_index]
        LOGGER.info(f'aim_sign: {aim_sign}')
        final_sign = sign * aim_sign
        label = self.segment_labels[end]
        mdl = self._create_node(NodeTypes.MULT_DOUBLE_LINEAR,
                                extra_part=f'{label}_tangent')
        if isinstance(length, pm.Attribute):
            pm.connectAttr(length, mdl.input1)
        else:
            mdl.input1.set(length)

        if isinstance(bend_attr, pm.Attribute):
            signed_attr = self._get_mult_double_attr(
                bend_attr, final_sign, extra_part=f'{name}_tangent_offset_sign')
            pm.connectAttr(signed_attr, mdl.input2)
        else:
            mdl.input1.set(bend_attr * final_sign)
        return mdl.output

    def _create_bend_anims_from_nulls(self, nulls, radii, scale_factor=1,
                                      shape_preset=ShapePresets.OCTAGON):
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
        assert isinstance(radii, (tuple, list))
        assert len(nulls) == len(radii)
        assert isinstance(scale_factor, (int, float))
        assert isinstance(shape_preset, str)
        labels = self._get_labels_from_cvs_amount(len(nulls))
        leader_anims = {}
        for i, (null, radius) in enumerate(zip(nulls, radii)):
            _scale = (radius * scale_factor,) * 3
            LOGGER.info(f'    - [{i}] null: {null}')
            LOGGER.info(f'    - [{i}] radius: {radius}')
            LOGGER.info(f'    - [{i}] using scale: {_scale}')
            if i and i < len(nulls) - 1:
                leader_anim = self._create_bend_anim(
                    name=labels[i],
                    parent=null,
                    shape_direction=self.aim_vector,
                    shape_preset=shape_preset,
                    scale=_scale,
                    matrix=pm.xform(null, q=True, ws=True, matrix=True),
                    pymonk_type=Ae.BEND_EXTREME_ANIMS
                )
                leader_anims[null] = leader_anim
        return leader_anims

    def _create_micro_anims_from_nulls(self, nulls, scale, radius,
                                       shape_preset=ShapePresets.OCTAGON):
        """
        Create anim controllers from given nulls
        :param nulls: list of nulls
        :type nulls: tuple, list
        :param scale: 3-dimensional scale value for the controller's shape.
        :type scale: [float, float, float], (float, float, float)
        :param radius:
        :type radius: float
        :param shape_preset: shape preset type (default is CIRCLE from
        ShapePresets).
        :type shape_preset: str
        :return: list of created controllers
        :rtype: list
        """
        anims = []
        for i, null in enumerate(nulls):
            leader_anim = self._create_micro_anim(
                **{'name': f'micro_{i + 1}',
                   'parent': null,
                   'shape_direction': self.aim_vector,
                   'shape_preset': shape_preset,
                   'scale': [_ * radius for _ in scale],
                   'matrix': pm.xform(null, q=True, ws=True, matrix=True)})
            anims.append(leader_anim)
        return anims

    def _get_length_attr(self, length_curve):
        ind = Indent(0)
        LOGGER.debug(f'{ind.nt()}Adding mass compensation on {self} '
                     f'ribbon...')
        # length_curve = self.length_curve
        assert length_curve is not None, f'Expected a length_curve, got: ' \
                                         f'{length_curve} of type: ' \
                                         f'{type(length_curve)}'

        curve_info_node = self._create_node(NodeTypes.CURVE_INFO)
        LOGGER.info(f'{ind.nt(1)}curve_info_node: {curve_info_node}')

        pm.connectAttr(length_curve, curve_info_node.inputCurve)

        current_length = curve_info_node.arcLength.get()
        LOGGER.info(f'{ind.nt(1)}current_length: {current_length}')

        self._add_attr('separator', ln='length_info', nn='[LENGTH INFO]')
        rest_length_attr = self._add_attr('double', 'rest_length',
                                          dv=current_length)
        assert rest_length_attr.get() > 0, 'Rest Length should not be equal ' \
                                           'to 0 to avoid divisions y 0.'
        # rest_length_attr.set(current_length)
        attr_model = Ae.CURRENT_LENGTH
        attr_model.dv = current_length
        # current_length_attr = self._add_attr('double', 'current_length',
        #                                      dv=current_length)
        current_length_attr = self._add_model_attribute(self.bend_system_grp,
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

    def _get_optional_stretch_ratio_attr(self, stretch_ratio_system_attr,
                                         blender=0.0):
        """
        :param stretch_ratio_system_attr: attribute that always holds the value
        of stretch ratio of the system.
        :return: resulting attribute that is equal to:
        - Default Value (1.0) if stretch_ratio_anim == 0.
        - stretch_ratio_system if stretch_ratio_anim == 1.
        """
        default_stretch_value = 1.0
        blend_colors = self._create_node(NodeTypes.BLEND_COLORS,
                              extra_part='stretch_ratio')
        pm.connectAttr(stretch_ratio_system_attr, blend_colors.color1R)
        # pm.connectAttr(, bend_colors.color2R)
        blend_colors.color2R.set(default_stretch_value)

        # pm.connectAttr(self.limb_stretch_amount_attr, blend_colors.blender)
        # Force stretch to 1 since bend doesn't work that well without it.
        if type(blender) is pm.Attribute:
            pm.connectAttr(blender, blend_colors.blender)
        else:
            blend_colors.blender.set(blender)

        return blend_colors.outputR

    def _get_optional_mass_comp_attr(self, mass_comp_system_attr):
        """
        :param mass_comp_system_attr: attribute that always holds the value
        of mass compensation of the system.
        :return: resulting attribute that is equal to:
        - Default Value (1.0) if mass_comp_anim == 0.
        - mass_comp_system if mass_comp_anim == 1.
        """
        default_value = 1.0
        blend_colors = self._create_node(NodeTypes.BLEND_COLORS,
                                         extra_part='mass_comp')
        pm.connectAttr(mass_comp_system_attr, blend_colors.color1R)
        # pm.connectAttr(, bend_colors.color2R)
        blend_colors.color2R.set(default_value)
        pm.connectAttr(self.mass_comp_amount_attr, blend_colors.blender)
        self.optional_mass_comp_node = blend_colors
        LOGGER.info(f'self.optional_mass_comp_node: '
                    f'{self.optional_mass_comp_node}')

        element = self.get_element(Ae.OPTIONAL_MASS_COMP_NODE)
        LOGGER.info(f'element: {element}')
        return blend_colors.outputR

    def _get_mass_comp_destination_attr(self, joint, axis):
        """
        Retrieves the destination attribute for mass compensation on the
        specified joint and axis.

        Args:
            joint (pm.Joint): The joint instance.
            axis (str): The axis name (e.g., 'x', 'y', 'z') for which mass
            compensation is needed.

        Returns:
            str: The destination attribute representing the final result of mass compensation.
        """
        destination = f'{joint}.s{axis}'
        connections = set(pm.listConnections(destination, p=True))
        if connections:
            for i, connection in enumerate(connections):
                name = f'{joint}{i + 1}_scale{axis}_mass_comp'
                mult = self._create_node(NodeTypes.MULT_DOUBLE_LINEAR,
                                         extra_part=name)
                pm.connectAttr(connection, mult.input1)
                pm.connectAttr(mult.output, destination, force=True)
                destination = mult.input2
        return destination

    def _get_global_scaled_length_attr(self):
        global_scaled_length_mdl = self._create_node(
            NodeTypes.MULT_DOUBLE_LINEAR, extra_part='global_scaled_length')

        pm.connectAttr(self.rest_length_attr, global_scaled_length_mdl.input1)
        pm.connectAttr(self.global_scale_attr, global_scaled_length_mdl.input2)
        return global_scaled_length_mdl.output

    def _get_stretch_ratio_attr(self, global_scaled_length_attr):
        """
        Divide current length by global_scaled length attr and result the
        result as a stretch_ratio attr.
        Args:
            global_scaled_length_attr (pm.Attribute): full length attribute.

        Returns:

        """
        # divide to get stretch ratio
        stretch_ratio_md = self._create_node(NodeTypes.MULTIPLY_DIVIDE,
                                             extra_part='stretch_ratio')
        stretch_ratio_md.operation.set(2)
        pm.connectAttr(self.current_length_attr, stretch_ratio_md.input1X)
        pm.connectAttr(global_scaled_length_attr, stretch_ratio_md.input2X)
        return stretch_ratio_md.outputX

    def _add_mass_compensation(self, follower_skin_joints):
        """
        :param follower_skin_joints: list of follower skin joints (follower
        of the bend deformation system)
        """
        assert isinstance(self.current_length_attr, pm.Attribute), \
            f'Expected a Pymel Attribute, got: {self.current_length_attr} of ' \
            f'type: {type(self.current_length_attr)}.'

        # Add attributes
        self._add_attr('separator', ln='stretch_info', nn='[STRETCH INFO]')
        system_stretch_ratio_attr = self._add_attr('double', 'stretch_ratio',
                                                   dv=1.0)
        system_mass_comp_attr = self._add_attr('double', 'mass_compensation',
                                               dv=1.0)

        global_scaled_length_attr = self._get_global_scaled_length_attr()
        stretch_ratio_attr = self._get_stretch_ratio_attr(
            global_scaled_length_attr)
        pm.connectAttr(stretch_ratio_attr, system_stretch_ratio_attr)

        mass_comp_output = add_mass_conservation(system_stretch_ratio_attr,
                                                 core_name=self.base_name,
                                                 side=self.side)
        pm.connectAttr(mass_comp_output, system_mass_comp_attr)

        optional_stretch_ratio_attr = self._get_optional_stretch_ratio_attr(
            system_stretch_ratio_attr, blender=self.default_stretch_blender)
        optional_mass_comp_attr = self._get_optional_mass_comp_attr(
            system_mass_comp_attr)

        for joint in follower_skin_joints:
            for axis in AXES:
                # source = self._get_mass_comp_source_attr(
                #     axis, optional_stretch_ratio_attr, optional_mass_comp_attr)
                source = optional_mass_comp_attr
                if axis == self.abs_aim_vector_name:
                    source = optional_stretch_ratio_attr
                destination = self._get_mass_comp_destination_attr(joint, axis)
                pm.connectAttr(source, destination)

    def _add_skin_proxy_on_joints(self, joints_list):
        """Add Skin Proxy on given joints."""
        self.skin_proxy_builder.items = joints_list
        self.skin_proxy_builder.name = self.label
        self.skin_proxy_builder.build()
        # if self.system_grp:
        #     pm.parent(self.skin_proxy_builder.system_grp, self.system_grp)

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
        skin_cluster = get_skin_cluster(curve)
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
        pm.parent(self.skin_proxy_curve, self.bend_system_grp)
        pm.skinCluster(skin_cluster, edit=True, maximumInfluences=2)

    def _create_bend_anim_null(self, pymonk_type, *args, **kwargs):
        """
        Create a null of given pymonk_type
        :param args:
        :type args:
        :param pymonk_type:
        :type pymonk_type:
        :param kwargs:
        :type kwargs:
        :return: null transform node
        :rtype: pm.nt.Transform
        """
        assert pymonk_type in (Ae.BEND_ANIM_NULLS, Ae.BEND_EXTREME_ANIM_NULLS)
        null = self._create_null(*args, pymonk_type=pymonk_type, **kwargs)
        return null

    def _rebuild_straight_curves(self, degree=3):
        for i, curve in enumerate(self.straight_curves):
            particle = 'out' if i else 'in'
            name = f'straight_{particle}'
            shape = self._create_node('nurbsCurve', extra_part=name,
                                      parent=self.bend_system_grp)
            rebuild_node = self._create_node('rebuildCurve', extra_part=name)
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
                naming_convention=self.naming_convention, blendshape_weight=0)
            blend_shape_nodes.append(node)
        return blend_shape_nodes

    def _get_cog_limb_from_root(self):
        """
        return the cog limb, assuming root hase only one child and that is
        the cog.
        TODO - Fix this if any other limb than cog appears to be a root child.
        :return:
        """
        children_amount = len(self.root.children)
        assert children_amount == 1, (f'Expected only 1 child to {self.root}, '
                                      f'got: {children_amount}.')
        return self.root.children[0]

    def _get_best_bend_anim_grp_parent(self):
        """
        Return the best controller to parent the bend anim groups to. This
        fixes the global scale issue occurring when those groups were parented
        to global anim grp: self.anim_grp.
        :return: best controller to parent the bend anim groups to and have
        the global scale behaving normally on ribbons and ikSpine rigged limbs.
        """
        # parent = self.global_anim_grp
        # parent = self.anim_grp
        # parent = self.root.fk_anims[0]
        cog_limb = self._get_cog_limb_from_root()
        return cog_limb.fk_anims[0]

    @abstractmethod
    def build(self):
        pass
