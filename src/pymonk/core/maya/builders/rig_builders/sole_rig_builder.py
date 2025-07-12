from typing import List, Tuple

import pymel.core as pm
from pymel.core import Attribute
from pymel.core.nodetypes import Transform, IkHandle

from smks_core.src.logging.singletons import LOGGER
from smks_core.src.logging.indent import Indent
from smks_core.src.maya.bounding_boxes import (
    create_plane_from_items_bounding_box)
from smks_core.src.linguistics.naming_conventions.sides import SideName
from smks_core.src.maya.nodes.attributes.add import add_separator, add_attr
from smks_core.src.maya.nodes.attributes.enums import MayaAttributeType
from smks_core.src.maya.nodes.attributes.get.cmds import \
    get_transform_rotate_order
from smks_core.src.maya.nodes.xforms.cmds import get_world_matrix
from smks_core.src.maya.nodes.xforms.utils import compare_matrices
from smks_core.src.maya.rigging.smart_create import get_matrix_from_position
from smks_core.src.maya.nodes.xforms.constants import MAYA_IDENTITY

from smks_core.src.pymonk.core.exceptions.builders import SolePlacementError

from smks_core.src.maya.nodes.dag.shapes.nurbs_curves.presets.enums import \
    ShapePreset
from smks_core.src.pymonk.core.exceptions.limbs.guides import (
    MissingTipGuideError)
from smks_core.src.pymonk.core.maya.builders.utils import (
    adjust_cube_ik_anim_shape)
from smks_core.src.pymonk.core.maya.builders.decorators import log_build
from smks_core.src.pymonk.core.maya.limbs.attributes.limb_attributes import (
    LimbAttribute)
from smks_core.src.pymonk.core.enums.pymonk_enum import PymonkEnum

from smks_core.src.pymonk.core.maya.builders.rig_builders.ik_rig_builder\
    import IkRigBuilder
from smks_core.src.maya.nodes.dg.enums import MayaDgType
from smks_core.src.pymonk.core.maya.limb_part_tools.anims.get import (
    get_parent_last_ik_anims)
from smks_core.src.pymonk.core.maya.limb_part_tools.label_connected_elements\
    import get_label_connected_item
from smks_core.src.pymonk.core.maya.limb_part_tools.system_nodes import (
    get_parent_last_ik_root_null, get_parent_last_ik_offset_null,
    get_parent_ik_handle_nulls)
from smks_core.src.pymonk.core.maya.limb_tools import (
    get_first_parent_limb_of_type, get_foot_parent_limb)
from smks_core.src.pymonk.core.maya.maya_limbs.maya_limb import MayaLimb
from smks_core.src.pymonk.core.maya.limb_hierarchy_tools import get_parent_limb


class SoleRigBuilder(IkRigBuilder):
    # region Enums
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
    # endregion

    def __init__(self, limb):
        super().__init__(limb)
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
        # self.foot = None
        # self.foot_ik_anim = None
        self.guide_transforms = None

        self.controller_names = (self.SolePart.HEEL,
                                 self.SolePart.IN,
                                 self.SolePart.OUT,
                                 self.SolePart.TIP)
    # region Properties
    @property
    def roll_attr(self) -> Attribute:
        return self._roll_attr

    @property
    def roll_anim_attr(self) -> Attribute:
        return self._roll_anim_attr

    @property
    def roll_offset_attr(self) -> Attribute:
        return self._roll_offset_attr

    @property
    def roll_break_angle_attr(self) -> Attribute:
        return self._roll_break_angle_attr

    @property
    def roll_break_decrease_limit_attr(self) -> Attribute:
        return self._roll_break_decrease_limit_attr

    @property
    def foot_flex_attr(self) -> Attribute:
        return self._foot_flex_attr

    @property
    def toes_flex_attr(self) -> Attribute:
        return self._toes_flex_attr

    @property
    def toes_twist_attr(self) -> Attribute:
        return self._toes_twist_attr

    @property
    def bank_attr(self) -> Attribute:
        return self._bank_attr

    @property
    def foot_reverse_ik_anim_offset_null(self) -> Transform:
        """
        Returns:
            first parent foot limbs and return its ik_offset_null
        """
        foot_parent_limb = get_first_parent_limb_of_type(self.limb,
                                                         PymonkEnum.FOOT)
        return foot_parent_limb.ik_offset_null

    @property
    def foot_reverse_ik_anim(self):
        return get_label_connected_item(self.limb,
                                        LimbAttribute.FOOT_REVERSE_IK_ANIM,
                                        recursive=True)

    @property
    def foot_ik_anim(self):
        return self.foot.ik_base_anim

    @property
    def ik_handles_parent(self):
        return self.offset_locators[-1]
    # endregion

    # region Class Methods
    @classmethod
    def get_parent_ik_handles(
            cls, limb: MayaLimb, recursive: bool = True) -> List[IkHandle]:
        """
        Recursively return a list of ik_handles from given pymel_limbs,
        up to every parent that has at least one. Recursion stops at the
        first limbs that has none.
        Args:
            limb:
            recursive:

        Returns:
            list of ik_handles for given PymelLimb of its parents, if any.
        """
        ik_handles = limb.ik_handles
        if not ik_handles:
            return []
        parent = get_parent_limb(limb)
        if parent and recursive:
            ik_handles.extend(cls.get_parent_ik_handles(parent, recursive))
        return ik_handles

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
    # endregion

    # region Public Methods
    @log_build
    def build(self):
        """
        Returns:

        """
        # self._pre_build()
        self._init_builder()
        self._init_attributes()

        self._initialize_limb_system_grp()

        self._create_sole_anims()
        self._parent_ik_parent_limb_ik_handles()

        adjust_cube_ik_anim_shape(self.foot_ik_anim, self.guide_transforms)
        self._create_sole_attributes()
        self._connect_sole_attributes()

        self._connect_ik_state()
        self._connect_all_parent_ik_controllers()
        self._create_or_update_limb_anim_set(anim_type_attributes=(
            LimbAttribute.FK_ANIMS, LimbAttribute.IK_ANIMS,))
        # self._post_build()
    # endregion

    # region Private Methods
    def _init_builder(self):
        self.foot = get_foot_parent_limb(self.limb)

        self.guide_transforms = list(self.limb.guide_joints)
        tip_guide = self.limb.tip_guide
        if not tip_guide:
            raise MissingTipGuideError(f'Expected tip_guide, got: {tip_guide}')
        self.guide_transforms.append(tip_guide)
        self.guide_transforms.reverse()

    def _init_attributes(self):
        """
        Initialize Fk and Ik attributes.
        """
        self.limb.attribute.add(LimbAttribute.FK)
        self.limb.attribute.add(LimbAttribute.IK)

    def _connect_all_parent_ik_controllers(self):
        parent_model = self.parent.model
        parent = self.parent
        all_parent_ik_root_nulls = get_parent_last_ik_root_null(parent)
        all_parent_ik_offset_nulls = get_parent_last_ik_offset_null(parent)
        all_parent_ik_anims = get_parent_last_ik_anims(parent)
        all_parent_ik_handle_nulls = get_parent_ik_handle_nulls(parent)
        if not all_parent_ik_handle_nulls:
            raise RuntimeError(f'Expected all_parent_ik_handle_nulls, '
                               f'got: {all_parent_ik_handle_nulls}.')

        parent = self.offset_locators[-1]

        toes_parent_limb = get_first_parent_limb_of_type(self.limb,
                                                         PymonkEnum.TOES)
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
            after_parent_matrix = pm.xform(parent, q=True, ws=True,
                                           matrix=True)
            parent = ik_anim

            compare_matrices(ik_offset_null_matrix, after_null_matrix)
            compare_matrices(parent_matrix, after_parent_matrix)

        toes_ik_anim = toes_parent_limb.ik_anims[0]
        reverse_toes_anim = all_parent_ik_anims[1]
        reverse_toes_anim_name = str(reverse_toes_anim)
        matrix = get_world_matrix(reverse_toes_anim_name)
        rotate_order = get_transform_rotate_order(reverse_toes_anim_name)
        ik_toes_anim_null = self._create_null(extra_part='ik_toes',
                                              matrix=matrix,
                                              parent=toes_ik_anim,
                                              rotate_order=rotate_order)
        ik_toes_connected_anim_null = self._create_null(
                extra_part='ik_toes_connected',
                matrix=matrix,
                parent=ik_toes_anim_null,
                rotate_order=rotate_order)
        radius = toes_guide_joints[0].radius.get()
        scale = (radius, ) * 3
        ik_toes_anim = self._create_anim(extra_part='ik_toes',
                                         shape_direction=self.limb.aim_vector,
                                         shape_preset=ShapePreset.SHIFTED_CUBE,
                                         matrix=matrix,
                                         scale=scale,
                                         parent=ik_toes_connected_anim_null,
                                         rotate_order=rotate_order)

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
            self.connect_single(root_null,
                                              LimbAttribute.IN_ROOT_NULL)
            self.connect_single(offset_null,
                                              LimbAttribute.IN_OFFSET_NULL)
        elif name == self.SolePart.OUT:
            self.connect_single(root_null,
                                              LimbAttribute.OUT_ROOT_NULL)
            self.connect_single(offset_null,
                                              LimbAttribute.OUT_OFFSET_NULL)
        elif name == self.SolePart.HEEL:
            self.connect_single(root_null,
                                              LimbAttribute.HEEL_ROOT_NULL)
            self.connect_single(offset_null,
                                              LimbAttribute.HEEL_OFFSET_NULL)
        elif name == self.SolePart.TIP:
            self.connect_single(root_null,
                                              LimbAttribute.TIP_ROOT_NULL)
            self.connect_single(offset_null,
                                              LimbAttribute.TIP_OFFSET_NULL)

    def _create_null_and_locator(
            self, name, parent=None,
            matrix=MAYA_IDENTITY) -> Tuple[Transform, Transform]:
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

        parent = self.foot.ik_offset_anim
        sys_parent = self.limb_system_grp
        pos_parent = create_plane_from_items_bounding_box(
                self.guide_transforms, parent=self.limb_system_grp)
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
        set_range = self._create_node(MayaDgType.SET_RANGE, extra_part=name)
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
        condition = self._create_node(MayaDgType.CONDITION,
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
        condition = self._create_node(MayaDgType.CONDITION,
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
        double = MayaAttributeType.DOUBLE
        dv = self.DefaultValue
        self._roll_anim_attr = add_attr(foot_ik_anim, double,
                                        LimbAttribute.ROLL,
                                        min_value=dv.MIN_ROT,
                                        max_value=dv.MAX_ROT)
        self._roll_break_angle_attr = add_attr(foot_ik_anim, double,
                                               LimbAttribute.ROLL_BREAK_ANGLE,
                                               min_value=dv.MIN_BREAK,
                                               max_value=dv.MAX_BREAK,
                                               dv=dv.BREAK)

        self._foot_flex_attr = add_attr(foot_ik_anim, double,
                                        LimbAttribute.FOOT_FLEX,
                                        min_value=dv.MIN_ROT,
                                        max_value=dv.MAX_ROT)
        self._toes_flex_attr = add_attr(foot_ik_anim, double,
                                        LimbAttribute.TOES_FLEX,
                                        min_value=dv.MIN_ROT,
                                        max_value=dv.MAX_ROT)
        self._toes_twist_attr = add_attr(foot_ik_anim, double,
                                         LimbAttribute.TOES_TWIST,
                                         min_value=dv.MIN_ROT,
                                         max_value=dv.MAX_ROT)
        self._bank_attr = add_attr(foot_ik_anim, double,
                                   LimbAttribute.BANK,
                                   min_value=dv.MIN_ROT,
                                   max_value=dv.MAX_ROT)

        # ik_anim_null attributes
        foot_ik_anim_null = foot_ik_anim.getParent()
        self._roll_break_decrease_limit_attr = add_attr(
                foot_ik_anim_null, double,
                LimbAttribute.ROLL_BREAK_DECREASE_LIMIT,
                min_value=dv.MIN_BREAK,
                max_value=dv.MAX_BREAK,
                dv=dv.BREAK_DECREASE)
        self._roll_offset_attr = add_attr(foot_ik_anim_null, double,
                                          LimbAttribute.ROLL_OFFSET,
                                          min_value=dv.MIN_ROT,
                                          max_value=dv.MAX_ROT)
        self._roll_attr = add_attr(foot_ik_anim_null, double,
                                   LimbAttribute.ROLL,
                                   min_value=dv.MIN_ROT,
                                   max_value=dv.MAX_ROT)

    def _get_negate_break_angle_attr(self) -> Attribute:
        """
        Returns:
            -1 * break angle
        """
        mdl = self._create_node(MayaDgType.MULT_DOUBLE_LINEAR,
                                extra_part='negate_break_angle')
        mdl.input1.set(-1)
        pm.connectAttr(self.roll_break_angle_attr, mdl.input2)
        return mdl.output

    def _get_roll_compute_attr(self, flex_compute_attr) -> Attribute:
        """Function that connects flex_compute_attr and
        self.roll_offset_attr to an addDoubleLinear node to get the sum of
        them, then connects the output value to the self.roll_attr"""

        add = self._create_node(MayaDgType.ADD_DOUBLE_LINEAR,
                                extra_part='foot_roll_compute')
        pm.connectAttr(flex_compute_attr, add.input1)
        pm.connectAttr(self.roll_offset_attr, add.input2)
        return add.output

    def _get_roll_minus_break_angle_attr(self) -> Attribute:
        negate_break_angle_attr = self._get_negate_break_angle_attr()
        add = self._create_node(MayaDgType.ADD_DOUBLE_LINEAR,
                                extra_part='foot_roll_minus_break_angle')
        pm.connectAttr(self.roll_attr, add.input1)
        pm.connectAttr(negate_break_angle_attr, add.input2)
        return add.output

    def _get_roll_break_decrease_attr(self) -> Attribute:
        roll_attr = self.roll_attr
        roll_break_angle_attr = self.roll_break_angle_attr
        roll_break_decrease_limit_attr = self.roll_break_decrease_limit_attr
        remap = self._create_node(MayaDgType.REMAP_VALUE,
                                  extra_part='roll_break_decrease')
        pm.connectAttr(roll_attr, remap.inputValue)
        pm.connectAttr(roll_break_angle_attr, remap.inputMin)
        pm.connectAttr(roll_break_decrease_limit_attr, remap.inputMax)
        pm.connectAttr(roll_break_angle_attr, remap.outputMin)
        return remap.outValue

    def _get_toes_break_angle_attr(
            self, roll_break_decrease_attr: Attribute) -> Attribute:
        """

        Args:
            roll_break_decrease_attr: decreasing value to apply when roll
            reaches and progresses over the break angle value.

        Returns:
            rotation value for the toes, with decreasing value to 90 degrees,
            as roll progressively goes over the break angle value.
        """
        cnd = self._create_node(MayaDgType.CONDITION,
                                extra_part='toes_break_angle')
        cnd.operation.set(4)  # set to Less Than
        self.roll_attr.connect(cnd.firstTerm)
        self.roll_break_angle_attr.connect(cnd.secondTerm)
        roll_break_decrease_attr.connect(cnd.colorIfFalseR)
        self.positive_roll_attr.connect(cnd.colorIfTrueR)
        return cnd.outColorR

    def _get_tip_break_angle_attr(
            self, roll_minus_break_angle_attr: Attribute) -> Attribute:
        """
        Args:
            roll_minus_break_angle_attr: roll value - break_angle

        Returns:
            Foot tip rotation value based on foot roll and break angle.
        """
        cnd = self._create_node(MayaDgType.CONDITION,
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

        roll_compute_attr = self._get_roll_compute_attr(flex_compute_attr)

        roll_compute_attr.connect(self.foot_reverse_ik_anim_offset_null.rx)

        tip_break_angle_attr.connect(self.limb.tip_offset_null.rx)
        self.negative_roll_attr.connect(self.limb.heel_offset_null.rx)

    def _connect_bank_attr(self):
        """
        Connect bank attr with a setRange and a condition node
        """
        new_range = (-180, 180)
        targets = (self.limb.out_offset_null.rz, self.limb.in_offset_null.rz)
        bank_attr = self.bank_attr
        if self.limb.side == SideName.RIGHT:
            targets = list(targets)
            targets.reverse()
            new_range = list(new_range)
            new_range.reverse()
            bank_attr = self._get_negated_attr(bank_attr)

        for i, target in enumerate(targets):
            sign_condition_attr = self._get_sign_condition_attr(bank_attr,
                                                                bool(i))
            sign_condition_attr.connect(target)

    def _connect_swing_attrs(self):
        """
        Returns:

        """
        dv = self.DefaultValue

        # TODO - Change tip_swing for swing Create sole_swing_locator
        tip_swing_attr = add_attr(self.foot.ik_base_anim,
                                  MayaAttributeType.DOUBLE,
                                  LimbAttribute.TIP_SWING,
                                  min_value=dv.MIN_ROT,
                                  max_value=dv.MAX_ROT)
        pm.connectAttr(tip_swing_attr, self.sole_tip_offset_locator.ry)

        # TODO - Create sole_heel_twist_locator
        heel_swing_attr = add_attr(self.foot_ik_anim, MayaAttributeType.DOUBLE,
                                   LimbAttribute.HEEL_SWING,
                                   min_value=dv.MIN_ROT, max_value=dv.MAX_ROT)
        # pm.connectAttr(heel_swing_attr, self.sole_heel_swing_locator.ry)
        pm.connectAttr(heel_swing_attr, self.sole_heel_offset_locator.ry)

    def _connect_sole_attributes(self):
        self.positive_roll_attr = self._get_sign_condition_attr(self.roll_attr,
                                                                1)
        self.negative_roll_attr = self._get_sign_condition_attr(
                self.roll_anim_attr, 0)
        self._connect_roll_and_break_attrs()
        self._connect_bank_attr()
        self._connect_swing_attrs()

    # def _get_all_parent_ik_handles(self):
    #     all_parent_ik_handles = self._recursive_get_parent_ik_handles(
    #         self.parent_pymel_limb)
    #     LOGGER.debug(f'all_parent_ik_handles: {all_parent_ik_handles}')

    # endregion
