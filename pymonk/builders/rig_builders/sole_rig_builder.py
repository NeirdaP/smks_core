import pymel.core as pm
from pymel.core.nodetypes import Transform

from smks_core.logging import LOGGER, Indent
from smks_core.maya.bounding_boxes import (get_items_bounding_box,
                                           get_dimensions_from_b_box,
                                           get_bounding_box_center,
                                           create_plane_from_items_bounding_box)
from smks_core.maya.rigging.smart_create import get_matrix_from_position
from smks_core.maya.xforms.constants import IDENTITY
from smks_core.pymonk.builders.rig_builders._base_rig_builder import (
    _BaseRigBuilder)

from smks_core.pymonk.exceptions import (SolePlacementError,
                                         LimbTypeError,
                                         NoFootError,
                                         BuilderError, )
from smks_core.pymonk.limbs.maya_limbs.pymel_limbs.pymel_limb_properties\
    import item_limb_property
from smks_core.maya.rigging.shapes.presets.config import ShapePreset
from smks_core.maya.attributes.add import add_attr, add_separator
from smks_core.pymonk.limbs.maya_limbs.model.model_attributes import (
    AttributesEnum as Ae)
from smks_core.pymonk.enums.pymonk_enum import PymonkEnum

from smks_core.pymonk.builders.rig_builders.ik_rig_builder import (
    IkRigBuilder)
from smks_core.maya.nodes import NodeType


class SoleRigBuilder(IkRigBuilder):
    class SolePart:
        HEEL = 'heel'
        IN = 'in'
        OUT = 'out'
        TIP = 'tip'

    class DefaultValue:
        MIN_ROT = -180
        MAX_ROT = 180
        MIN_BREAK = 0
        MAX_BREAK = 180
        BREAK = 45
        BREAK_DECREASE = 90

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._roll_anim_attr = None
        self._roll_offset_attr = None
        self._roll_attr = None
        self._roll_break_angle_attr = None
        self._roll_break_decrease_limit_attr = None
        self._bank_attr = None
        self._positive_roll_attr = None
        self._negative_roll_attr = None

        self.offset_locators = []
        self.pos_offset_locators = []

        self.sole_tip_offset_locator = None
        self.sole_heel_offset_locator = None

        # attributes to initialize during init_builder
        self.foot_parent_limb = None
        self.foot_ik_anim = None
        self.foot_ik_offset_anim = None
        self.guide_transforms = None

        self.controller_names = (self.SolePart.HEEL,
                                 self.SolePart.IN,
                                 self.SolePart.OUT,
                                 self.SolePart.TIP)


    def _init_builder(self):
        self.foot_parent_limb = self.get_foot_parent_limb()
        self.foot_ik_anim = self._get_foot_ik_base_anim()
        self.foot_ik_offset_anim = self._get_foot_ik_offset_anim()
        self.guide_transforms = list(self.guide_joints)
        self.guide_transforms.append(self.tip_guide)
        self.guide_transforms.reverse()

    in_root_null = item_limb_property(Ae.IN_ROOT_NULL, None)
    out_root_null = item_limb_property(Ae.OUT_ROOT_NULL, None)
    heel_root_null = item_limb_property(Ae.HEEL_ROOT_NULL, None)
    tip_root_null = item_limb_property(Ae.TIP_ROOT_NULL, None)
    in_offset_null = item_limb_property(Ae.IN_OFFSET_NULL, None)
    out_offset_null = item_limb_property(Ae.OUT_OFFSET_NULL, None)
    heel_offset_null = item_limb_property(Ae.HEEL_OFFSET_NULL, None)
    tip_offset_null = item_limb_property(Ae.TIP_OFFSET_NULL, None)

    @property
    def roll_attr(self):
        return self._roll_attr

    @property
    def roll_anim_attr(self):
        return self._roll_anim_attr

    @property
    def roll_offset_attr(self):
        return self._roll_offset_attr

    @property
    def roll_break_angle_attr(self):
        return self._roll_break_angle_attr

    @property
    def roll_break_decrease_limit_attr(self):
        return self._roll_break_decrease_limit_attr

    @property
    def foot_flex_attr(self):
        return self._foot_flex_attr

    @property
    def toes_flex_attr(self):
        return self._toes_flex_attr

    @property
    def toes_twist_attr(self):
        return self._toes_twist_attr

    @property
    def bank_attr(self):
        return self._bank_attr

    @property
    def foot_reverse_ik_anim_offset_null(self):
        """
        Find the first parent foot limbs and return its ik_offset_null
        :return:
        :rtype:
        """
        foot_parent_limb = self.get_first_parent_limb_of_type(
            PymonkEnum.FOOT)
        return foot_parent_limb.ik_offset_null

    @property
    def foot_reverse_ik_anim(self):
        return self.get_label_connected_item(Ae.FOOT_REVERSE_IK_ANIM,
                                             recursive=True)

    @property
    def ik_handle_null(self):
        return self.get_element(Ae.IK_HANDLE_NULL)

    def get_parent_ik_handles(self, recursive: bool=True) -> list:
        """
        Recursively return a list of ik_handles from given pymel_limbs,
        up to every parent that has at least one. Recursion stops at the
        first limbs that has none.
        Args:
            recursive:

        Returns:
            list of ik_handles for given PymelLimb of its parents, if any.
        """
        ik_handles = self.ik_handles
        if not ik_handles:
            return []
        parent = self.parent
        if parent and recursive:
            ik_handles.extend(
                    parent.get_parent_ik_handles(recursive=recursive))
        return ik_handles

    def get_parent_ik_handle_nulls(self, recursive: bool=True) -> list:
        """
        Recursively return a list of ik_handle_nulls from given pymel_limbs,
        up to every parent that has at least one. Recursion stops at the
        first limbs that has none.
        Args:
            recursive:

        Returns:
            list of ik_handles for given PymelLimb of its parents, if any
        """
        ik_handle_nulls = []
        ik_handle_null = self.ik_handle_null
        if not ik_handle_null:
            return ik_handle_nulls
        ik_handle_nulls.append(ik_handle_null)

        parent = self.parent
        if parent and recursive:
            parent_ik_handle_nulls = parent.get_parent_ik_handle_nulls(
                    recursive=recursive)
            ik_handle_nulls.extend(parent_ik_handle_nulls)
        return ik_handle_nulls

    def get_label_connected_item(self, label_attribute: str,
                                 recursive: bool=True) -> Transform:
        """
        Recursively return the first element that is connected to given
        pymel_limbs label attribute, starting from given pymel_limbs,
        up to every parent limbs.
        Args:
            label_attribute: label attribute name
            recursive: defaults to True.

        Returns:
            Node connected to given label attribute if any.

        """
        element = self.get_element(label_attribute)
        if element:
            return element
        if recursive:
            return self.parent.get_label_connected_item(label_attribute,
                                                        recursive=recursive)

    def get_foot_parent_limb(self, recursive=True) -> _BaseRigBuilder:
        """
        Recursively return the first foot limbs found from given pymel_limbs, up
        to every parent in the asset_structure.
        :return: list of ik_handles for given PymelLimb of it's parents, is any
        :rtype: pm.nt.Transform
        """
        ind = Indent(0)
        if self.is_root:
            raise NoFootError('Reached Root without finding any foot.')
        if self.is_foot:
            return self
        if recursive:
            return self.parent.get_foot_parent_limb(recursive=recursive)

    def _init_attributes(self):
        """
        Initialize Fk and Ik attributes.
        """
        self.add_attribute(Ae.FK)
        self.add_attribute(Ae.IK)

    def _get_foot_ik_base_anim(self) -> Transform:
        """
        Recursively return the first ik_tip_anim controller found from given
        pymel_limbs, up to every parent.
        :return: ik_base_anim connected to the first foot parent limbs.
        :rtype: pm.nt.Transform
        """
        ind = Indent(0)
        foot_parent_limb = self.foot_parent_limb
        ik_base_anim = foot_parent_limb.get_element(Ae.IK_BASE_ANIM)
        return ik_base_anim

    def _get_foot_ik_offset_anim(self):
        """
        Recursively return the first ik_tip_anim controller found from given
        pymel_limbs, up to every parent.
        :return: ik_offset_anim connected to the first foot parent limbs.
        :rtype: pm.nt.Transform
        """
        foot_parent_limb = self.foot_parent_limb
        ik_offset_anim = foot_parent_limb.get_element(Ae.IK_OFFSET_ANIM)
        return ik_offset_anim

    def get_ik_offset_null(self, recursive=True) -> Transform:
        """
        Recursively return the first ik_offset null found from given
        pymel_limbs, up to every parent.
        Args:
            recursive: defaults to True.

        Returns:
            List of ik_handles for given PymelLimb of its parents, if any.
        """
        ik_offset_null = self.ik_offset_null
        if self.is_root and not ik_offset_null:
            raise BuilderError('Reached the root without finding any '
                               'ik_offset_null.')
        if ik_offset_null:
            return ik_offset_null
        if recursive:
            return self.parent.get_ik_offset_null(recursive=recursive)

    def get_parent_last_ik_anims(self, recursive=True) -> list:
        """
        Recursively return a list of ik controllers, starting from given
        pymel_limbs, all the way up to the root of the hierarchy. Recursion
        stops at the first limbs that has none.
        Args:
            recursive: defaults to True

        Returns:
            list of last ik controllers
        """
        ik_anims = self.ik_anims
        if not ik_anims:
            return ik_anims
        recursive_ik_anims = [self.ik_anims[-1], ]

        parent = self.parent
        if parent and recursive:
            parent_ik_anims = parent.get_parent_last_ik_anims(
                    recursive=recursive)
            if parent_ik_anims:
                recursive_ik_anims.extend(parent_ik_anims)
        return recursive_ik_anims

    def get_parent_last_ik_root_null(self, recursive=True) -> list:
        """
        Recursively return a list of ik controllers, starting from given
        pymel_limbs, all the way up to the root of the hierarchy. Recursion
        stops at the first limbs that has none.
        Args:
            recursive: defaults to True.

        Returns:
            list of last ik root nulls
        """
        ik_root_null = self.ik_root_null
        if not ik_root_null:
            return ik_root_null

        parent = self.parent
        ik_root_nulls = [ik_root_null, ]
        if parent:
            parent_ik_root_nulls = parent.get_parent_last_ik_root_null(
                    recursive=recursive)
            if parent_ik_root_nulls:
                ik_root_nulls.extend(parent_ik_root_nulls)
        return ik_root_nulls

    def get_parent_last_ik_offset_null(self, recursive=True) -> list:
        """
        Recursively return a list of ik controllers, starting from given
        pymel_limbs, all the way up to the root of the hierarchy. Recursion
        stops at the first limbs that has none.
        Args:
            recursive: defaults to True.

        Returns:
            List of last ik root nulls.

        """
        ik_offset_null = self.ik_offset_null
        if not ik_offset_null:
            return ik_offset_null
        ik_offset_nulls = [ik_offset_null, ]

        parent = self.parent
        if parent and recursive:
            parent_ik_offset_nulls = parent.get_parent_last_ik_offset_null(
                    recursive=recursive)
            if parent_ik_offset_nulls:
                ik_offset_nulls.extend(parent_ik_offset_nulls)
        return ik_offset_nulls

    @classmethod
    def _get_sole_labels_from_guides(cls, guide_transforms):
        positions = [pm.xform(guide, q=True, ws=True, t=True) for guide in
                     guide_transforms]
        abs_x_positions = []
        z_positions = []
        for i, position in enumerate(positions):
            x, y, z = position
            abs_x_positions.append(abs(x))
            z_positions.append(z)

        names = {}
        for guide_transform, position in zip(guide_transforms, positions):
            x, y, z = position
            if abs(x) == min(abs_x_positions):
                names[guide_transform] = cls.SolePart.IN
            if abs(x) == max(abs_x_positions):
                names[guide_transform] = cls.SolePart.OUT
            if z == min(z_positions):
                names[guide_transform] = cls.SolePart.HEEL
            if z == max(z_positions):
                names[guide_transform] = cls.SolePart.TIP

        if not len(names) == len(guide_transforms):
            raise SolePlacementError(f'Unable to clearly identify tip, heel, '
                                     f'in and out elements.')
        return names

    # def _get_all_parent_ik_handles(self):
    #     all_parent_ik_handles = self._recursive_get_parent_ik_handles(
    #         self.parent_pymel_limb)
    #     LOGGER.debug(f'all_parent_ik_handles: {all_parent_ik_handles}')

    def _connect_all_parent_ik_controllers(self):
        parent_model = self.parent.model
        parent = self.parent
        all_parent_ik_root_nulls = parent.get_parent_last_ik_root_null()
        all_parent_ik_offset_nulls = parent.get_parent_last_ik_offset_null()
        all_parent_ik_anims = parent.get_parent_last_ik_anims()
        all_parent_ik_handle_nulls = parent.get_parent_ik_handle_nulls()

        parent = self.offset_locators[-1]

        toes_parent_limb = self.get_first_parent_limb_of_type(PymonkEnum.TOES)
        toes_guide_joints = toes_parent_limb.guide_joints

        for ik_root_null, ik_offset_null, ik_anim \
                in zip(all_parent_ik_root_nulls, all_parent_ik_offset_nulls,
                       all_parent_ik_anims):

            ik_offset_null_matrix = pm.xform(ik_offset_null, q=True, ws=True,
                                             matrix=True)
            parent_matrix = pm.xform(parent, q=True, ws=True, matrix=True)

            pm.parent(ik_root_null, parent, absolute=True)

            after_null_matrix = pm.xform(ik_offset_null, q=True, ws=True,
                                         matrix=True)
            after_parent_matrix = pm.xform(parent, q=True, ws=True, matrix=True)
            parent = ik_anim

            self._compare_matrices(ik_offset_null_matrix, after_null_matrix)
            self._compare_matrices(parent_matrix, after_parent_matrix)

        toes_ik_anim = toes_parent_limb.ik_anims[0]
        reverse_toes_anim = all_parent_ik_anims[1]
        matrix = pm.xform(reverse_toes_anim, q=True, ws=True, matrix=True)
        ik_toes_anim_null = self._create_null(name='ik_toes', matrix=matrix,
                                              parent=toes_ik_anim)
        ik_toes_connected_anim_null = self._create_null(
                name='ik_toes_connected', matrix=matrix,
                parent=ik_toes_anim_null)
        radius = toes_guide_joints[0].radius.get()
        scale = (radius, ) * 3
        ik_toes_anim = self._create_anim(
            name='ik_toes', shape_direction=self.aim_vector,
            shape_preset=ShapePreset.SHIFTEDCUBE, matrix=matrix,
            scale=scale,
            parent=ik_toes_connected_anim_null)

        negated_toes_height_attr = self._get_negated_attr(self.toes_flex_attr)

        negated_toes_height_attr.connect(ik_toes_connected_anim_null.rx)
        self.toes_twist_attr.connect(ik_toes_connected_anim_null.ry)

        reverse_tip_ik_handle_null = all_parent_ik_handle_nulls[0]
        pm.parent(reverse_tip_ik_handle_null, ik_toes_anim)
        ik_toes_anim.t.set(lock=True)
        ik_toes_anim.r.set(lock=True)
        ik_toes_anim.s.set(lock=True)

    def _assign_to_variable(self, name: str, offset_null: Transform,
                            root_null: Transform):
        """
        Assign offset_null item to one of the 4 Sub parts of the Sole,
        based on given name (in, out, heel or tip)
        Args:
            name: sub part name.
            offset_null: transform node that will receive rotation.
        connection.
            root_null: transform node that should be re-parented without
        disturbing the offset_null's local rotation values.
        """
        if name not in self.controller_names:
            raise NameError(f'Unable to identify sub part name {name}.')
        if name == self.SolePart.IN:
            self.in_root_null = root_null
            self.in_offset_null = offset_null
        elif name == self.SolePart.OUT:
            self.out_root_null = root_null
            self.out_offset_null = offset_null
        elif name == self.SolePart.HEEL:
            self.heel_root_null = root_null
            self.heel_offset_null = offset_null
        elif name == self.SolePart.TIP:
            self.tip_root_null = root_null
            self.tip_offset_null = offset_null

    def _create_null_and_locator(self, name, parent=None, matrix=IDENTITY):
        null = self._create_null(name, parent=parent, matrix=matrix)
        locator = self._create_locator(name, parent=null, matrix=matrix)
        return null, locator

    def _create_sole_anims(self):
        """
        Create anim controllers for every guide_joint the limbs has
        """
        ind = Indent(0)

        guide_transforms = self.guide_transforms

        try:
            sole_dict = self._get_sole_labels_from_guides(guide_transforms)
        except SolePlacementError as e:
            raise SolePlacementError(f'{e}. Please verify {self} guides '
                                     f'placement.')

        parent = self.foot_ik_offset_anim
        sys_parent = self.system_grp
        pos_parent = create_plane_from_items_bounding_box(
                self.guide_transforms, parent=self.system_grp)
        for i, guide in enumerate(guide_transforms):
            position = pm.xform(guide, q=True, ws=True, t=True)
            kwargs = {'matrix': get_matrix_from_position(position)}
            LOGGER.debug(f'{ind.nt(1)}Searching for key {guide} in sole_dict'
                         f' {sole_dict}')
            name = sole_dict.get(guide)
            LOGGER.debug(f'{ind.nt(2)}name {name}.')

            root_null, offset_loc = self._create_null_and_locator(
                    f'{name}_offset', parent=parent, **kwargs)

            sys_null, sys_loc = self._create_null_and_locator(
                f'{name}_sys_offset', parent=sys_parent, **kwargs)

            pos_null, pos_loc = self._create_null_and_locator(
                    f'{name}_pos_offset', parent=pos_parent, **kwargs)

            sys_loc.t.connect(offset_loc.t)
            pm.pointConstraint(pos_loc, sys_loc, mo=True)

            for loc in (offset_loc, sys_loc):
                loc.t.set(lock=True)
                loc.s.set(lock=True)
                loc.lodVisibility.set(False)

            if name == self.SolePart.TIP:
                self.sole_tip_offset_locator = offset_loc
            elif name == self.SolePart.HEEL:
                self.sole_heel_offset_locator = offset_loc
            self._assign_to_variable(name, offset_loc, root_null)

            parent = offset_loc
            sys_parent = sys_loc
            self.offset_locators.append(offset_loc)
            self.pos_offset_locators.append(offset_loc)

    def _create_and_connect_set_range(self, name, old_range, new_range, attr):
        old_min, old_max = old_range
        new_min, new_max = new_range
        set_range = self._create_node(NodeType.SET_RANGE, extra_part=name)
        set_range.oldMinX.set(old_min)
        set_range.oldMaxX.set(old_max)
        set_range.minX.set(new_min)
        set_range.maxX.set(new_max)
        pm.connectAttr(attr, set_range.valueX)
        return set_range.outValueX

    def _create_and_connect_condition(self, input_angle_attr,
                                      target, positive=True):
        """
        Create a condition node for given input_angle_attr
        :param input_angle_attr:
        :type input_angle_attr:
        :param target:
        :type target:
        :param positive:
        :type positive:
        :return:
        :rtype:
        """
        attr_name = input_angle_attr.attrName()
        LOGGER.debug(f'positive: {positive}')
        LOGGER.debug(f'target: {target}')
        sign = 'posi' if positive else 'nega'
        condition = self._create_node(NodeType.CONDITION,
                                      extra_part=f'{attr_name}_{sign}tive')
        pm.connectAttr(input_angle_attr, condition.firstTerm)
        condition.secondTerm.set(0)
        if positive:
            condition.operation.set(3)  # Greater or Equal
        else:
            condition.operation.set(4)  # Less Than
        pm.connectAttr(input_angle_attr, condition.colorIfTrueR)
        condition.colorIfFalseR.set(0)
        return condition.outColorR

    def _get_sign_condition_attr(self, input_attr, positive=True):
        """
        :param positive: True for range(0, +infinity), False for
        range(-infinity, 0)
        :type positive: bool, int
        :return: either a positive or negative range of self.roll_attr's value.
        :rtype: pm.Attribute
        """
        attr_name = input_attr.attrName()
        LOGGER.debug(f'positive: {positive}')
        sign = 'posi' if positive else 'nega'
        condition = self._create_node(NodeType.CONDITION,
                                      extra_part=f'{attr_name}_{sign}tive')
        pm.connectAttr(input_attr, condition.firstTerm)
        condition.secondTerm.set(0)
        if positive:
            condition.operation.set(3)  # Greater or Equal
        else:
            condition.operation.set(4)  # Less Than
        pm.connectAttr(input_attr, condition.colorIfTrueR)
        condition.colorIfFalseR.set(0)
        return condition.outColorR

    def _create_sole_attributes(self):
        """
        Create all necessary attribute for the reverse, on the foot controller.
        """
        # Anim attributes
        foot_ik_anim = self.foot_ik_anim
        add_separator(foot_ik_anim, 'Foot')
        dv = self.DefaultValue
        self._roll_anim_attr = add_attr(foot_ik_anim, 'double',
                                        Ae.ROLL,
                                        min_value=dv.MIN_ROT,
                                        max_value=dv.MAX_ROT)
        self._roll_break_angle_attr = add_attr(foot_ik_anim, 'double',
                                               Ae.ROLL_BREAK_ANGLE,
                                               min_value=dv.MIN_BREAK,
                                               max_value=dv.MAX_BREAK,
                                               dv=dv.BREAK)

        self._foot_flex_attr = add_attr(foot_ik_anim, 'double',
                                        Ae.FOOT_FLEX,
                                        min_value=dv.MIN_ROT,
                                        max_value=dv.MAX_ROT)
        self._toes_flex_attr = add_attr(foot_ik_anim, 'double',
                                        Ae.TOES_FLEX,
                                        min_value=dv.MIN_ROT,
                                        max_value=dv.MAX_ROT)
        self._toes_twist_attr = add_attr(foot_ik_anim, 'double',
                                         Ae.TOES_TWIST,
                                         min_value=dv.MIN_ROT,
                                         max_value=dv.MAX_ROT)
        self._bank_attr = add_attr(foot_ik_anim, 'double',
                                   Ae.BANK,
                                   min_value=dv.MIN_ROT,
                                   max_value=dv.MAX_ROT)

        # ik_anim_null attributes
        foot_ik_anim_null = foot_ik_anim.getParent()
        self._roll_break_decrease_limit_attr = add_attr(
            foot_ik_anim_null, 'double',
            Ae.ROLL_BREAK_DECREASE_LIMIT,
            min_value=dv.MIN_BREAK,
            max_value=dv.MAX_BREAK,
            dv=dv.BREAK_DECREASE)
        self._roll_offset_attr = add_attr(foot_ik_anim_null, 'double',
                                          Ae.ROLL_OFFSET,
                                          min_value=dv.MIN_ROT,
                                          max_value=dv.MAX_ROT)
        self._roll_attr = add_attr(foot_ik_anim_null, 'double',
                                   Ae.ROLL,
                                   min_value=dv.MIN_ROT,
                                   max_value=dv.MAX_ROT)

    def _get_negate_break_angle_attr(self):
        """
        :return: -1 * break angle
        :rtype: pm.Attribute
        """
        mdl = self._create_node(NodeType.MULT_DOUBLE_LINEAR,
                                extra_part='negate_break_angle')
        mdl.input1.set(-1)
        pm.connectAttr(self.roll_break_angle_attr, mdl.input2)
        return mdl.output

    def _get_negated_attr(self, input_attr):
        """
        :return: -1 * roll
        :rtype: pm.Attribute
        """
        attr_name = input_attr.attrName()
        mdl = self._create_node(NodeType.MULT_DOUBLE_LINEAR,
                                extra_part=f'negated_{attr_name}')
        mdl.input1.set(-1)
        pm.connectAttr(input_attr, mdl.input2)
        return mdl.output

    def _get_roll_compute_attr(self, flex_compute_attr):
        """Function that connects flex_compute_attr and
        self.roll_offset_attr to an addDoubleLinear node to get the sum of
        them, then connects the output value to the self.roll_attr"""

        add = self._create_node(NodeType.ADD_DOUBLE_LINEAR,
                                extra_part='foot_roll_compute')
        pm.connectAttr(flex_compute_attr, add.input1)
        pm.connectAttr(self.roll_offset_attr, add.input2)
        return add.output

    def _get_roll_minus_break_angle_attr(self):
        negate_break_angle_attr = self._get_negate_break_angle_attr()
        add = self._create_node(NodeType.ADD_DOUBLE_LINEAR,
                                extra_part='foot_roll_minus_break_angle')
        pm.connectAttr(self.roll_attr, add.input1)
        pm.connectAttr(negate_break_angle_attr, add.input2)
        return add.output

    def _get_roll_break_decrease_attr(self):
        roll_attr = self.roll_attr
        roll_break_angle_attr = self.roll_break_angle_attr
        roll_break_decrease_limit_attr = self.roll_break_decrease_limit_attr
        remap = self._create_node(NodeType.REMAP_VALUE,
                                  extra_part='roll_break_decrease')
        pm.connectAttr(roll_attr, remap.inputValue)
        pm.connectAttr(roll_break_angle_attr, remap.inputMin)
        pm.connectAttr(roll_break_decrease_limit_attr, remap.inputMax)
        pm.connectAttr(roll_break_angle_attr, remap.outputMin)
        return remap.outValue

    def _get_toes_break_angle_attr(self, roll_break_decrease_attr):
        """
        :param roll_break_decrease_attr: decreasing value to apply when roll
        reaches and progresses over the break angle value.
        :type roll_break_decrease_attr: pm.Attribute
        :return: rotation value for the toes, with decreasing value to 90
        degrees, as roll progressively goes over the break angle value.
        :rtype: pm.Attribute
        """
        cnd = self._create_node(NodeType.CONDITION,
                                extra_part='toes_break_angle')
        cnd.operation.set(4)  # set to Less Than
        self.roll_attr.connect(cnd.firstTerm)
        self.roll_break_angle_attr.connect(cnd.secondTerm)
        roll_break_decrease_attr.connect(cnd.colorIfFalseR)
        self.positive_roll_attr.connect(cnd.colorIfTrueR)
        return cnd.outColorR

    def _get_tip_break_angle_attr(self, roll_minus_break_angle_attr):
        """
        :param roll_minus_break_angle_attr: roll value - break_angle
        :type roll_minus_break_angle_attr: pm.Attribute
        :return: foot tip rotation value based on foot roll and break angle.
        :rtype: pm.Attribute
        """
        cnd = self._create_node(NodeType.CONDITION,
                                extra_part='tip_break_angle')
        cnd.operation.set(2)  # set to Greater Than
        self.roll_attr.connect(cnd.firstTerm)
        self.roll_break_angle_attr.connect(cnd.secondTerm)
        cnd.colorIfFalseR.set(0.0)
        roll_minus_break_angle_attr.connect(cnd.colorIfTrueR)
        return cnd.outColorR

    def _connect_roll_and_break_attrs(self):
        """
        Connect roll and roll_break_angle attributes to a node set in order to
        efficiently drive the rotations of:
        - self.foot_reverse_ik_anim.rx
        - self.tip_offset_null.rx
        - self.heel_offset_null.rx
        """

        self.roll_anim_attr.connect(self.roll_attr)
        roll_minus_break_angle_attr = self._get_roll_minus_break_angle_attr()

        roll_break_decrease_attr = self._get_roll_break_decrease_attr()
        toes_break_angle_attr = self._get_toes_break_angle_attr(
            roll_break_decrease_attr)
        tip_break_angle_attr = self._get_tip_break_angle_attr(
            roll_minus_break_angle_attr)

        flex_compute_attr = self._get_add_double_attr(self.foot_flex_attr,
                                                      toes_break_angle_attr,
                                                      extra_part='compute')

        # toes_break_angle_attr.connect(self.foot_reverse_ik_anim_offset_null.rx)
        # self.foot_flex_attr.connect(self.foot_reverse_ik_anim.rx)

        roll_compute_attr = self._get_roll_compute_attr(flex_compute_attr)
        roll_compute_attr.connect(self.foot_reverse_ik_anim_offset_null.rx)

        tip_break_angle_attr.connect(self.tip_offset_null.rx)
        self.negative_roll_attr.connect(self.heel_offset_null.rx)

    def _connect_bank_attr(self):
        """
        Connect bank attr with a setRange and a condition node
        """
        new_range = (-180, 180)
        targets = (self.out_offset_null.rz, self.in_offset_null.rz)
        bank_attr = self.bank_attr
        if self.side == PymonkEnum.RIGHT:
            targets = list(targets)
            targets.reverse()
            new_range = list(new_range)
            new_range.reverse()
            bank_attr = self._get_negated_attr(bank_attr)

        for i, target in enumerate(targets):
            sign_condition_attr = self._get_sign_condition_attr(bank_attr,
                                                                bool(i))
            sign_condition_attr.connect(target)

    @staticmethod
    def _get_foot_parent_limb(pymel_limb):
        parent_pymel_limb = pymel_limb.getParent()
        parent_limb_type = parent_pymel_limb.otherType.get()
        if parent_limb_type != PymonkEnum.FOOT:
            raise LimbTypeError(f'expected a {PymonkEnum.FOOT} parent limbs, '
                                f'got {parent_pymel_limb} of type '
                                f'{parent_limb_type}.')
        return parent_pymel_limb

    def get_first_parent_limb_of_type(self, sought_type: str,
                                      recursive: bool=True) -> _BaseRigBuilder:
        """
        Return the first pymel_limbs instance of sought_type (assuming there
        is one.)
        Args:
            sought_type: limb type name.
            recursive: defaults to True.

        Returns:
            MayaLimb instance
        """
        if self.type == sought_type:
            return self
        if recursive:
            return self.parent.get_first_parent_limb_of_type(
                    sought_type, recursive=recursive)

    def _connect_swing_attrs(self):
        """
        Returns:

        """
        dv = self.DefaultValue

        # TODO - Change tip_swing for swing Create sole_swing_locator
        tip_swing_attr = add_attr(self.foot_ik_anim, 'double',
                                  Ae.TIP_SWING,
                                  min_value=dv.MIN_ROT,
                                  max_value=dv.MAX_ROT)
        pm.connectAttr(tip_swing_attr, self.sole_tip_offset_locator.ry)

        # swing_attr = add_attr(self.foot_ik_anim, 'double', Ae.SWING,
        #                           min_value=dv.MIN_ROT, max_value=dv.MAX_ROT)
        # pm.connectAttr(swing_attr, self.sole_swing_locator.ry)

        # TODO - Create sole_heel_twist_locator
        heel_swing_attr = add_attr(self.foot_ik_anim, 'double', Ae.HEEL_SWING,
                                   min_value=dv.MIN_ROT, max_value=dv.MAX_ROT)
        # pm.connectAttr(heel_swing_attr, self.sole_heel_swing_locator.ry)
        pm.connectAttr(heel_swing_attr, self.sole_heel_offset_locator.ry)

    def _parent_followers_ik_handles(self):
        """
        Look through all follower limbs and parent their ik handle (if they
        have any) to the first controller.
        """
        for follower in self.followers:
            try:
                ik_handles = follower.ik_handle_null
            except Exception as e:
                LOGGER.warning(str(e))
                ik_handles = follower.ik_handles
            if ik_handles:
                pm.select(cl=True)
                pm.parent(ik_handles, self.offset_locators[-1])
            self._connect_follower_ik_attr(follower)

    def _connect_sole_attributes(self):
        self.positive_roll_attr = self._get_sign_condition_attr(self.roll_attr,
                                                                1)
        self.negative_roll_attr = self._get_sign_condition_attr(
                self.roll_anim_attr, 0)
        self._connect_roll_and_break_attrs()
        self._connect_bank_attr()
        self._connect_swing_attrs()

    def build(self):
        """
        Returns:

        """
        self._pre_build()
        self._init_builder()
        self._init_attributes()
        self.system_grp = self._create_group(name='system',
                                             parent=self.global_system_grp)
        self._create_sole_anims()
        self._parent_followers_ik_handles()

        self._adjust_cube_ik_anim_shape(self.foot_ik_anim,
                                        self.guide_transforms)
        self._create_sole_attributes()
        self._connect_sole_attributes()

        self._connect_ik_state()
        self._connect_all_parent_ik_controllers()
        self._create_or_update_limb_anim_set(anim_type_attributes=(
            Ae.FK_ANIMS, Ae.IK_ANIMS,))
        self._post_build()

