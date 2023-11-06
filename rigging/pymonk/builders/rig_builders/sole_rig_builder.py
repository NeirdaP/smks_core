import pymel.core as pm

from smks_core.logging import LOGGER, Indent

from smks_core.rigging.pymonk.limbs.maya_limbs.pymel_limbs.\
    pymel_limb_exceptions import SolePlacementError, LimbTypeError, \
    MissingPymelLimbAttributeError
from smks_core.rigging.pymonk.limbs.maya_limbs.pymel_limbs.\
    pymel_limb_properties import item_limb_property
from smks_core.rigging.shapes_lib import ShapePresets
from smks_core.utils.maya.attributes import add_attr
from smks_core.utils.maya.bounding_boxes import get_items_bounding_box
from smks_core.rigging.pymonk.limbs.maya_limbs.pymel_limbs.\
    pymel_limb_attributes import AttributesEnum
from smks_core.rigging.pymonk.settings.pymonk_enum import PymonkEnum

from smks_core.rigging.pymonk.builders.rig_builders.ik_rig_builder \
    import IkRigBuilder
from smks_core.utils.maya.node_types import NodeTypes


class SoleRigBuilder(IkRigBuilder):
    class SubPartsNames:
        HEEL = 'heel'
        IN = 'in'
        OUT = 'out'
        TIP = 'tip'

    class DefaultValues:
        MIN_ROT = -180
        MAX_ROT = 180
        MIN_BREAK = 0
        MAX_BREAK = 180
        BREAK = 45
        BREAK_DECREASE = 90

    def __init__(self, pymel_limb, limb_settings):
        super().__init__(pymel_limb, limb_settings)
        self._roll_anim_attr = None
        self._roll_offset_attr = None
        self._roll_attr = None
        self._roll_break_angle_attr = None
        self._roll_break_decrease_limit_attr = None
        self._bank_attr = None
        self._positive_roll_attr = None
        self._negative_roll_attr = None
        self.offset_locators = []
        self.sole_tip_offset_locator = None
        self.sole_heel_offset_locator = None
        self.foot_parent_limb = None
        self.foot_ik_anim = None
        self.foot_ik_offset_anim = None
        self.guide_transforms = None

        self.controller_names = (self.SubPartsNames.HEEL,
                                 self.SubPartsNames.IN,
                                 self.SubPartsNames.OUT,
                                 self.SubPartsNames.TIP)


    def _init_builder(self):
        self.foot_parent_limb = self._recursive_get_foot_parent_limb(
            self.pymel_limb)
        self.foot_ik_anim = self._get_foot_ik_base_anim(
            self.pymel_limb)
        self.foot_ik_offset_anim = self._get_foot_ik_offset_anim(
            self.pymel_limb)
        self.guide_transforms = list(self.guide_joints)
        self.guide_transforms.append(self.tip_guide)
        self.guide_transforms.reverse()

    in_root_null = item_limb_property('in_root_null', None)
    out_root_null = item_limb_property('out_root_null', None)
    heel_root_null = item_limb_property('heel_root_null', None)
    tip_root_null = item_limb_property('tip_root_null', None)
    in_offset_null = item_limb_property('in_offset_null', None)
    out_offset_null = item_limb_property('out_offset_null', None)
    heel_offset_null = item_limb_property('heel_offset_null', None)
    tip_offset_null = item_limb_property('tip_offset_null', None)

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

    @staticmethod
    def _get_limb_ik_handles(pymel_limb):
        """
        Get a list of limbs's ik handles
        :param pymel_limb: limbs to get ik handles from.
        :type pymel_limb: PymelLimb
        :return: list of ik handles if any, or empty list.
        :rtype: list
        """
        LOGGER.debug(f'pymel_limbs: {pymel_limb}')
        try:
            ik_handles = pymel_limb.get_ik_handles()
            LOGGER.debug(f'ik_handles: {ik_handles}')
            return ik_handles
        except MissingPymelLimbAttributeError as e:
            LOGGER.error(str(e))
            return []

    @staticmethod
    def _get_limb_ik_handle_null(pymel_limb):
        """
        Get a list of limbs's ik handle null
        :param pymel_limb: limbs to get ik handles from.
        :type pymel_limb: PymelLimb
        :return: ik handle null if any, or None.
        :rtype: pm.nt.Transform, None
        """
        LOGGER.debug(f'pymel_limbs: {pymel_limb}')
        try:
            ik_handle_null = pymel_limb.get_ik_handle_null()[0]
            LOGGER.debug(f'ik_handle_null: {ik_handle_null}')
            return ik_handle_null
        except MissingPymelLimbAttributeError as e:
            LOGGER.error(str(e))
            return None

    @classmethod
    def _recursive_get_parent_ik_handles(cls, pymel_limb):
        """
        Recursively return a list of ik_handles from given pymel_limbs,
        up to every parent that has at least one. Recursion stops at the
        first limbs that has none.
        :param pymel_limb: starting pymel_limbs
        :type pymel_limb: PymelLimb
        :return: list of ik_handles for given PymelLimb of it's parents, is any
        :rtype: list
        """
        LOGGER.debug(f'Getting ik handles from {pymel_limb}...')
        ik_handles = cls._get_limb_ik_handles(pymel_limb)
        if not ik_handles:
            return ik_handles
        parent_pymel_limb = pymel_limb.getParent()
        if parent_pymel_limb:
            ik_handles.extend(
                cls._recursive_get_parent_ik_handles(parent_pymel_limb))
        return ik_handles

    @classmethod
    def _recursive_get_parent_ik_handle_nulls(cls, pymel_limb):
        """
        Recursively return a list of ik_handle_nulls from given pymel_limbs,
        up to every parent that has at least one. Recursion stops at the
        first limbs that has none.
        :param pymel_limb: starting pymel_limbs
        :type pymel_limb: PymelLimb
        :return: list of ik_handles for given PymelLimb of it's parents, is any
        :rtype: list
        """
        LOGGER.debug(f'Getting ik handles from {pymel_limb}...')
        ik_handle_nulls = []
        ik_handle_null = cls._get_limb_ik_handle_null(pymel_limb)
        if not ik_handle_null:
            return ik_handle_nulls
        ik_handle_nulls.append(ik_handle_null)

        parent_pymel_limb = pymel_limb.getParent()
        if parent_pymel_limb:
            ik_handle_nulls.extend(
                cls._recursive_get_parent_ik_handles(parent_pymel_limb))
        return ik_handle_nulls

    @classmethod
    def _recursive_get_label_connected_item(cls, pymel_limb, label_attribute):
        """
        Recursively return the first element that is connected to given
        pymel_limbs label attribute, starting from given pymel_limbs,
        up to every parent limbs.
        :param pymel_limb: starting pymel_limbs
        :type pymel_limb: PymelLimb
        :param label_attribute: label attribute name
        :type label_attribute: str
        :return: list of ik_handles for given PymelLimb of it's parents, is any
        :rtype: pm.nt.Transform
        """
        LOGGER.debug(f'Getting any item connected to '
                     f'{pymel_limb}.{label_attribute}...')
        try:
            return pymel_limb.get_connected_element(label_attribute)
        except Exception as e:
            LOGGER.debug(str(e))
            return cls._recursive_get_label_connected_item(
                pymel_limb.getParent(), label_attribute)

    @classmethod
    def _recursive_get_foot_parent_limb(cls, pymel_limb):
        """
        Recursively return the first foot limbs found from given pymel_limbs, up
        to every parent in the asset_structure.
        :param pymel_limb: starting pymel_limbs
        :type pymel_limb: PymelLimb
        :return: list of ik_handles for given PymelLimb of it's parents, is any
        :rtype: pm.nt.Transform
        """
        ind = Indent(0)
        LOGGER.info(f'Looking for {pymel_limb}\'s other type...')
        if pymel_limb.otherType.get() == PymonkEnum.FOOT:
            LOGGER.info(f'{ind.nt(1)}{pymel_limb} is a Foot!')
            return pymel_limb
        return cls._recursive_get_foot_parent_limb(pymel_limb.getParent())

    def _init_attributes(self):
        self.pymel_limb.add_attr('double', AttributesEnum.FK, keyable=False)
        self.pymel_limb.add_attr('double', AttributesEnum.IK, keyable=True)

    def _get_foot_ik_base_anim(self, pymel_limb):
        """
        Recursively return the first ik_tip_anim controller found from given
        pymel_limbs, up to every parent.
        :param pymel_limb: starting pymel_limbs
        :type pymel_limb: PymelLimb
        :return: ik_base_anim connected to the first foot parent limbs.
        :rtype: pm.nt.Transform
        """
        ind = Indent(0)
        foot_parent_limb = self.foot_parent_limb
        LOGGER.info(f'{ind.nt(2)}getting ik base anim from {foot_parent_limb}...')
        ik_base_anim = foot_parent_limb.get_connected_element(
            AttributesEnum.IK_BASE_ANIM)
        LOGGER.info(f'{ind.nt(2)}ik_base_anim: {ik_base_anim}')
        return ik_base_anim

    def _get_foot_ik_offset_anim(self, pymel_limb):
        """
        Recursively return the first ik_tip_anim controller found from given
        pymel_limbs, up to every parent.
        :param pymel_limb: starting pymel_limbs
        :type pymel_limb: PymelLimb
        :return: ik_offset_anim connected to the first foot parent limbs.
        :rtype: pm.nt.Transform
        """
        ind = Indent(0)
        foot_parent_limb = self.foot_parent_limb
        LOGGER.info(f'{ind.nt(2)}getting ik base anim from {foot_parent_limb}...')
        ik_offset_anim = foot_parent_limb.get_connected_element(
            AttributesEnum.IK_OFFSET_ANIM)
        LOGGER.info(f'{ind.nt(2)}ik_offset_anim: {ik_offset_anim}')
        return ik_offset_anim

    @classmethod
    def _recursive_get_foot_reverse_ik_anim(cls, pymel_limb):
        """
        Recursively return the first foot_ik_anim controller found from given
        pymel_limbs, up to every parent.
        :param pymel_limb: starting pymel_limbs
        :type pymel_limb: PymelLimb
        :return: list of ik_handles for given PymelLimb of it's parents, is any
        :rtype: pm.nt.Transform
        """
        return cls._recursive_get_label_connected_item(
            pymel_limb, AttributesEnum.FOOT_REVERSE_IK_ANIM)

    # @classmethod
    # def _recursive_get_foot_reverse_ik_anim_offset_null(cls, pymel_limbs):
    #     """
    #     Recursively return the first foot_ik_anim controller found from given
    #     pymel_limbs, up to every parent.
    #     :param pymel_limbs: starting pymel_limbs
    #     :type pymel_limbs: PymelLimb
    #     :return: list of ik_handles for given PymelLimb of it's parents, is any
    #     :rtype: pm.nt.Transform
    #     """
    #     return cls._recursive_get_label_connected_item(
    #         pymel_limbs, AttributesEnum.FOOT_REVERSE_IK_ANIM_OFFSET)

    @classmethod
    def _recursive_get_ik_offset_null(cls, pymel_limb):
        """
        Recursively return the first ik_offset null found from given
        pymel_limbs, up to every parent.
        :param pymel_limb: starting pymel_limbs
        :type pymel_limb: PymelLimb
        :return: list of ik_handles for given PymelLimb of it's parents, is any
        :rtype: pm.nt.Transform
        """
        return cls._recursive_get_label_connected_item(
            pymel_limb, AttributesEnum.IK_OFFSET_NULL)

    @classmethod
    def _recursive_get_parent_last_ik_anim(cls, pymel_limb):
        """
        Recursively return a list of ik controllers, starting from given
        pymel_limbs, all the way up to the root of the hierarchy. Recursion
        stops at the first limbs that has non.
        :param pymel_limb: starting pymel_limbs
        :type pymel_limb: PymelLimb
        :return: list of last ik controllers
        :rtype: list
        """
        LOGGER.debug(f'Getting last ik anims from {pymel_limb}...')
        try:
            ik_controller = pymel_limb.get_ik_anims()[-1]
            if not ik_controller:
                return None
        except MissingPymelLimbAttributeError as e:
            LOGGER.debug(str(e))
            return None

        parent_pymel_limb = pymel_limb.getParent()
        ik_controllers = [ik_controller, ]
        if parent_pymel_limb:
            parent_ik_controllers = \
                cls._recursive_get_parent_last_ik_anim(parent_pymel_limb)
            if parent_ik_controllers:
                ik_controllers.extend(parent_ik_controllers)
        return ik_controllers

    @classmethod
    def _recursive_get_parent_last_ik_root_null(cls, pymel_limb):
        """
        Recursively return a list of ik controllers, starting from given
        pymel_limbs, all the way up to the root of the hierarchy. Recursion
        stops at the first limbs that has non.
        :param pymel_limb: starting pymel_limbs
        :type pymel_limb: PymelLimb
        :return: list of last ik root nulls
        :rtype: list
        """
        LOGGER.debug(f'Getting ik root nulls from {pymel_limb}...')
        try:
            ik_root_null = pymel_limb.get_ik_root_null()
            if not ik_root_null:
                return None
        except MissingPymelLimbAttributeError as e:
            LOGGER.debug(str(e))
            return None

        parent_pymel_limb = pymel_limb.getParent()
        ik_root_nulls = [ik_root_null, ]
        if parent_pymel_limb:
            parent_ik_root_nulls = \
                cls._recursive_get_parent_last_ik_root_null(parent_pymel_limb)
            if parent_ik_root_nulls:
                ik_root_nulls.extend(parent_ik_root_nulls)
        return ik_root_nulls

    @classmethod
    def _recursive_get_parent_last_ik_offset_null(cls, pymel_limb):
        """
        Recursively return a list of ik controllers, starting from given
        pymel_limbs, all the way up to the root of the hierarchy. Recursion
        stops at the first limbs that has non.
        :param pymel_limb: starting pymel_limbs
        :type pymel_limb: PymelLimb
        :return: list of last ik root nulls
        :rtype: list
        """
        LOGGER.debug(f'Getting ik root nulls from {pymel_limb}...')
        try:
            ik_offset_null = pymel_limb.get_ik_offset_null()
            if not ik_offset_null:
                return None
        except MissingPymelLimbAttributeError as e:
            LOGGER.debug(str(e))
            return None

        parent_pymel_limb = pymel_limb.getParent()
        ik_offset_nulls = [ik_offset_null, ]
        if parent_pymel_limb:
            parent_ik_offset_nulls = \
                cls._recursive_get_parent_last_ik_offset_null(parent_pymel_limb)
            if parent_ik_offset_nulls:
                ik_offset_nulls.extend(parent_ik_offset_nulls)
        return ik_offset_nulls

    @classmethod
    def _get_sole_labels_from_guides(cls, guide_transforms):
        ind = Indent(0)
        positions = [pm.xform(guide, q=True, ws=True, t=True) for guide in
                     guide_transforms]
        LOGGER.info(f'positions: {positions}')
        abs_x_positions = []
        z_positions = []
        for i, position in enumerate(positions):
            LOGGER.info(f'{i}: {position}')
            x, y, z = position
            abs_x_positions.append(abs(x))
            z_positions.append(z)

        names = {}
        for guide_transform, position in zip(guide_transforms, positions):
            x, y, z = position
            LOGGER.info(f'{ind.nt(1)}guide_transform: {guide_transform}')
            LOGGER.info(f'{ind.nt(2)}x: {x}')
            LOGGER.info(f'{ind.nt(2)}y: {y}')
            LOGGER.info(f'{ind.nt(2)}z: {z}')

            LOGGER.info(f'{ind.nt(3)}Checking if x ({x}) == min('
                        f'abs_x_positions) ({min(abs_x_positions)})')
            if abs(x) == min(abs_x_positions):
                LOGGER.info(f'{ind.nt(4)}Yes!')
                names[guide_transform] = cls.SubPartsNames.IN

            LOGGER.info(f'{ind.nt(3)}Checking if x ({x}) == max('
                        f'abs_x_positions)'
                        f' ({max(abs_x_positions)})')
            if abs(x) == max(abs_x_positions):
                LOGGER.info(f'{ind.nt(4)}Yes!')
                names[guide_transform] = cls.SubPartsNames.OUT

            LOGGER.info(f'{ind.nt(3)}Checking if z ({z}) == min(z_positions)'
                        f' ({min(z_positions)})')
            if z == min(z_positions):
                LOGGER.info(f'{ind.nt(4)}Yes!')
                names[guide_transform] = cls.SubPartsNames.HEEL

            LOGGER.info(f'{ind.nt(3)}Checking if z ({z}) == max(z_positions)'
                        f' ({max(z_positions)})')
            if z == max(z_positions):
                LOGGER.info(f'{ind.nt(4)}Yes!')
                names[guide_transform] = cls.SubPartsNames.TIP

        LOGGER.info(f'{ind.nt()}names dict:')
        for key, value in names.items():
            LOGGER.info(f'{ind.nt(1)}- {key}: {value}')

        if not len(names) == len(guide_transforms):
            raise SolePlacementError(f'Unable to clearly identify tip, heel, '
                                     f'in and out elements.')
        return names

    # def _get_all_parent_ik_handles(self):
    #     all_parent_ik_handles = self._recursive_get_parent_ik_handles(
    #         self.parent_pymel_limb)
    #     LOGGER.debug(f'all_parent_ik_handles: {all_parent_ik_handles}')

    def _connect_all_parent_ik_controllers(self):
        all_parent_ik_root_nulls = self._recursive_get_parent_last_ik_root_null(
            self.parent_pymel_limb)
        LOGGER.info(f'all_parent_ik_root_nulls: {all_parent_ik_root_nulls}')
        all_parent_ik_offset_nulls = \
            self._recursive_get_parent_last_ik_offset_null(
                self.parent_pymel_limb)
        LOGGER.info(f'all_parent_ik_offset_nulls: {all_parent_ik_offset_nulls}')
        all_parent_ik_anims = self._recursive_get_parent_last_ik_anim(
            self.parent_pymel_limb)
        LOGGER.info(f'all_parent_ik_controllers: {all_parent_ik_anims}')

        all_parent_ik_handle_nulls = self._recursive_get_parent_ik_handle_nulls(
            self.parent_pymel_limb)
        LOGGER.info(f'all_parent_ik_handle_nulls: {all_parent_ik_handle_nulls}')

        parent = self.offset_locators[-1]
        LOGGER.info(f'parent: {parent}')

        toes_parent_limb = self._recursive_get_first_parent_limb_of_type(
            self.pymel_limb, PymonkEnum.TOES)
        toes_guide_joints = toes_parent_limb.get_guide_joints()

        for ik_root_null, ik_offset_null, ik_anim \
                in zip(all_parent_ik_root_nulls, all_parent_ik_offset_nulls,
                       all_parent_ik_anims):
            LOGGER.info(f'ik_root_null: {ik_root_null}')
            LOGGER.info(f'ik_offset_null: {ik_offset_null}')
            LOGGER.info(f'ik_anim: {ik_anim}')

            ik_offset_null_matrix = pm.xform(ik_offset_null, q=True, ws=True,
                                             matrix=True)
            parent_matrix = pm.xform(parent, q=True, ws=True, matrix=True)

            LOGGER.info(f'parenting ik_root_null {ik_root_null} to parent '
                        f'{parent}...')
            pm.parent(ik_root_null, parent, absolute=True)

            after_null_matrix = pm.xform(ik_offset_null, q=True, ws=True,
                                         matrix=True)
            after_parent_matrix = pm.xform(parent, q=True, ws=True, matrix=True)
            parent = ik_anim

            self._compare_matrices(ik_offset_null_matrix, after_null_matrix)
            self._compare_matrices(parent_matrix, after_parent_matrix)

        toes_ik_anim = toes_parent_limb.get_ik_anims()[0]
        reverse_toes_anim = all_parent_ik_anims[1]
        matrix = pm.xform(reverse_toes_anim, q=True, ws=True, matrix=True)
        ik_toes_anim_null = self._create_null(name='ik_toes', matrix=matrix,
                                              parent=toes_ik_anim)
        radius = toes_guide_joints[0].radius.get()
        scale = [radius, ] * 3
        ik_toes_anim = self._create_anim(
            name='ik_toes', shape_direction=self.aim_vector,
            shape_preset=ShapePresets.SHIFTEDCUBE, matrix=matrix,
            scale=scale,
            parent=ik_toes_anim_null)
        reverse_tip_ik_handle_null = all_parent_ik_handle_nulls[0]

        negated_toes_height_attr = self._get_negated_attr(self.toes_flex_attr)
        pm.connectAttr(negated_toes_height_attr, ik_toes_anim.rx)

        pm.connectAttr(self.toes_twist_attr, ik_toes_anim.ry)
        pm.parent(reverse_tip_ik_handle_null, ik_toes_anim)

    def _assign_to_variable(self, name, offset_null, root_null):
        """
        Assign offset_null item to one of the 4 Sub parts of the Sole,
        based on given name (in, out, heel or tip)
        :param name: sub part name.
        :type name: str
        :param offset_null: transform node that will receive rotation.
        connection.
        :type offset_null: pm.nt.Transform
        :param root_null: transform node that should be re-parented without
        disturbing the offset_null's local rotation values.
        :type root_null: pm.nt.Transform
        """
        if name not in self.controller_names:
            raise NameError(f'Unable to identify sub part name {name}.')
        if name == self.SubPartsNames.IN:
            self.in_root_null = root_null
            self.in_offset_null = offset_null
        elif name == self.SubPartsNames.OUT:
            self.out_root_null = root_null
            self.out_offset_null = offset_null
        elif name == self.SubPartsNames.HEEL:
            self.heel_root_null = root_null
            self.heel_offset_null = offset_null
        elif name == self.SubPartsNames.TIP:
            self.tip_root_null = root_null
            self.tip_offset_null = offset_null

    def _create_sole_anims(self):
        """
        Create anim controllers for every guide_joint the limbs has
        """
        ind = Indent(0)

        guide_transforms = self.guide_transforms

        try:
            sole_dict = self._get_sole_labels_from_guides(guide_transforms)
        except SolePlacementError as e:
            raise SolePlacementError(f'{e}. Please verify {self.pymel_limb} '
                                     f'guides placement.')

        parent = self.foot_ik_offset_anim
        for guide in guide_transforms:
            kwargs = {'matrix': pm.xform(guide, q=True, ws=True,
                                         matrix=True)}
            LOGGER.debug(f'{ind.nt(1)}Searching for key {guide} in sole_dict'
                         f' {sole_dict}')
            name = sole_dict.get(guide)
            LOGGER.debug(f'{ind.nt(2)}name {name}.')
            root_null = self._create_null(name, parent=parent, **kwargs)
            offset_locator = self._create_locator(f'{name}_offset',
                                               parent=root_null, **kwargs)
            self.offset_locators.append(offset_locator)
            # anim = self._create_ik_anim(name, parent=root_null,
            #                             shape_preset=ShapePresets.SPHERE,
            #                             **kwargs)
            # self._duplicate_guide_jnt_shape(guide_jnt, ctrl)
            LOGGER.debug(f'Updating null\'s {root_null} position from guide_jnt'
                         f' {guide}...')
            pm.xform(root_null, ws=True, ro=self.aim_vector)

            # pm.parentConstraint(controller, self.skin_joints[i])

            parent = offset_locator
            offset_locator.t.set(lock=True)
            offset_locator.s.set(lock=True)
            offset_locator.lodVisibility.set(False)
            if name == self.SubPartsNames.TIP:
                self.sole_tip_offset_locator = offset_locator
            elif name == self.SubPartsNames.HEEL:
                self.sole_heel_offset_locator = offset_locator
            self._assign_to_variable(name, offset_locator, root_null)

    def _update_foot_ik_anim_shape(self):
        foot_ik_anim = self.foot_ik_anim
        LOGGER.info(f'foot_ik_anim: {foot_ik_anim}')
        guide_transforms = self.guide_transforms
        guide_transforms.append(foot_ik_anim)
        bbox = [-1, -1, -1, 1, 1, 1]
        LOGGER.debug(f'bbox: {bbox} (before)')
        bbox = get_items_bounding_box(guide_transforms, include_shapes=False)
        LOGGER.debug(f'bbox: {bbox} (after)')
        minx, miny, minz, maxx, maxy, maxz = bbox
        coordinates = (
            ((5, 9), (minx, miny, maxz)),
            ((6, 14), (minx, miny, minz)),
            ((3, 15), (minx, maxy, minz)),
            ((0, 4), (minx, maxy, maxz)),

            ((8, 10), (maxx, miny, maxz)),
            ((7, 13), (maxx, miny, minz)),
            ((2, 12), (maxx, maxy, minz)),
            ((1, 11), (maxx, maxy, maxz)),
        )
        for indexes, position in coordinates:
            vertices = [f'{foot_ik_anim}.cv[{i}]' for i in indexes]
            pm.xform(vertices, ws=True, t=position)

    def _create_and_connect_set_range(self, name, old_range, new_range, attr):
        old_min, old_max = old_range
        new_min, new_max = new_range
        set_range = self._create_node(NodeTypes.SET_RANGE, extra_part=name)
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
        condition = self._create_node(NodeTypes.CONDITION,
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
        condition = self._create_node(NodeTypes.CONDITION,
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
        add_attr(foot_ik_anim, 'separator', 'Foot')
        dv = self.DefaultValues
        self._roll_anim_attr = add_attr(foot_ik_anim, 'double',
                                        AttributesEnum.ROLL,
                                        min_value=dv.MIN_ROT,
                                        max_value=dv.MAX_ROT)
        self._roll_break_angle_attr = add_attr(foot_ik_anim, 'double',
                                               AttributesEnum.ROLL_BREAK_ANGLE,
                                               min_value=dv.MIN_BREAK,
                                               max_value=dv.MAX_BREAK,
                                               dv=dv.BREAK)

        self._foot_flex_attr = add_attr(foot_ik_anim, 'double',
                                        AttributesEnum.FOOT_FLEX,
                                        min_value=dv.MIN_ROT,
                                        max_value=dv.MAX_ROT)
        self._toes_flex_attr = add_attr(foot_ik_anim, 'double',
                                        AttributesEnum.TOES_FLEX,
                                        min_value=dv.MIN_ROT,
                                        max_value=dv.MAX_ROT)
        self._toes_twist_attr = add_attr(foot_ik_anim, 'double',
                                         AttributesEnum.TOES_TWIST,
                                         min_value=dv.MIN_ROT,
                                         max_value=dv.MAX_ROT)
        self._bank_attr = add_attr(foot_ik_anim, 'double',
                                   AttributesEnum.BANK,
                                   min_value=dv.MIN_ROT,
                                   max_value=dv.MAX_ROT)

        # ik_anim_null attributes
        foot_ik_anim_null = foot_ik_anim.getParent()
        self._roll_break_decrease_limit_attr = add_attr(
            foot_ik_anim_null, 'double',
            AttributesEnum.ROLL_BREAK_DECREASE_LIMIT,
            min_value=dv.MIN_BREAK,
            max_value=dv.MAX_BREAK,
            dv=dv.BREAK_DECREASE)
        self._roll_offset_attr = add_attr(
            foot_ik_anim_null, 'double',
            AttributesEnum.ROLL_OFFSET,
            min_value=dv.MIN_ROT,
            max_value=dv.MAX_ROT)
        self._roll_attr = add_attr(
            foot_ik_anim_null, 'double',
            AttributesEnum.ROLL,
            min_value=dv.MIN_ROT,
            max_value=dv.MAX_ROT)

    def _get_negate_break_angle_attr(self):
        """
        :return: -1 * break angle
        :rtype: pm.Attribute
        """
        mdl = self._create_node(NodeTypes.MULT_DOUBLE_LINEAR,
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
        mdl = self._create_node(NodeTypes.MULT_DOUBLE_LINEAR,
                                extra_part=f'negated_{attr_name}')
        mdl.input1.set(-1)
        pm.connectAttr(input_attr, mdl.input2)
        return mdl.output

    def _get_roll_compute_attr(self):
        """Function that connects self.roll_anim_attr and
        self.roll_offset_attr to an addDoubleLinear node to get the sum of
        them, then connects the output value to the self.roll_attr"""

        add = self._create_node(NodeTypes.ADD_DOUBLE_LINEAR,
                                extra_part='foot_roll_compute')
        pm.connectAttr(self.roll_anim_attr, add.input1)
        pm.connectAttr(self.roll_offset_attr, add.input2)
        return add.output

    def _get_roll_minus_break_angle_attr(self):
        negate_break_angle_attr = self._get_negate_break_angle_attr()
        add = self._create_node(NodeTypes.ADD_DOUBLE_LINEAR,
                                extra_part='foot_roll_minus_break_angle')
        pm.connectAttr(self.roll_attr, add.input1)
        pm.connectAttr(negate_break_angle_attr, add.input2)
        return add.output

    def _get_roll_break_decrease_attr(self):
        roll_attr = self.roll_attr
        roll_break_angle_attr = self.roll_break_angle_attr
        roll_break_decrease_limit_attr = self.roll_break_decrease_limit_attr
        remap = self._create_node(NodeTypes.REMAP_VALUE,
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
        cnd = self._create_node(NodeTypes.CONDITION, extra_part='toes_break_angle')
        cnd.operation.set(4)  # set to Less Than
        pm.connectAttr(self.roll_attr, cnd.firstTerm)
        pm.connectAttr(self.roll_break_angle_attr, cnd.secondTerm)
        pm.connectAttr(roll_break_decrease_attr, cnd.colorIfFalseR)
        pm.connectAttr(self.positive_roll_attr, cnd.colorIfTrueR)
        return cnd.outColorR

    def _get_tip_break_angle_attr(self, roll_minus_break_angle_attr):
        """
        :param roll_minus_break_angle_attr: roll value - break_angle
        :type roll_minus_break_angle_attr: pm.Attribute
        :return: foot tip rotation value based on foot roll and break angle.
        :rtype: pm.Attribute
        """
        cnd = self._create_node(NodeTypes.CONDITION, extra_part='tip_break_angle')
        cnd.operation.set(2)  # set to Greater Than
        pm.connectAttr(self.roll_attr, cnd.firstTerm)
        pm.connectAttr(self.roll_break_angle_attr, cnd.secondTerm)
        cnd.colorIfFalseR.set(0.0)
        pm.connectAttr(roll_minus_break_angle_attr, cnd.colorIfTrueR)
        return cnd.outColorR

    def _connect_roll_and_break_attrs(self):
        """
        Connect roll and roll_break_angle attributes to a node set in order to
        efficiently drive the rotations of:
        - self.foot_reverse_ik_anim.rx
        - self.tip_offset_null.rx
        - self.heel_offset_null.rx
        """
        roll_compute_attr = self._get_roll_compute_attr()
        pm.connectAttr(roll_compute_attr, self.roll_attr)
        roll_minus_break_angle_attr = self._get_roll_minus_break_angle_attr()

        roll_break_decrease_attr = self._get_roll_break_decrease_attr()
        toes_break_angle_attr = self._get_toes_break_angle_attr(
            roll_break_decrease_attr)
        tip_break_angle_attr = self._get_tip_break_angle_attr(
            roll_minus_break_angle_attr)

        pm.connectAttr(toes_break_angle_attr,
                       self.foot_reverse_ik_anim_offset_null.rx)
        pm.connectAttr(self.foot_flex_attr, self.foot_reverse_ik_anim.rx)
        pm.connectAttr(tip_break_angle_attr, self.tip_offset_null.rx)
        pm.connectAttr(self.negative_roll_attr, self.heel_offset_null.rx)

    def _connect_bank_attr(self):
        """
        Connect bank attr with a setRange and a condition node
        """
        new_range = (-180, 180)
        targets = (self.out_offset_null.rz, self.in_offset_null.rz)
        bank_attr = self.bank_attr
        if self.side_name == PymonkEnum.RIGHT:
            targets = list(targets)
            targets.reverse()
            new_range = list(new_range)
            new_range.reverse()
            bank_attr = self._get_negated_attr(bank_attr)

        for i, target in enumerate(targets):
            sign_condition_attr = self._get_sign_condition_attr(bank_attr,
                                                                bool(i))
            pm.connectAttr(sign_condition_attr, target)

    # def _recursive_get_highest_parent_null(self, item):
    #     parent = item.getParent()
    #     if parent.getShapes():
    #         return item
    #     else:
    #         return self._recursive_get_highest_parent_null(parent)

    # def _parent_sole_controllers_to_foot_ik_anim(self):
    #     """
    #     Parent the first of ik sole controllers to foot_ik_anim controller.
    #     """
    #     null = self._recursive_get_highest_parent_null(self.offset_locators[0])
    #     null.setParent(self.foot_ik_offset_anim)

    @staticmethod
    def _get_foot_parent_limb(pymel_limb):
        parent_pymel_limb = pymel_limb.getParent()
        parent_limb_type = parent_pymel_limb.otherType.get()
        if parent_limb_type != PymonkEnum.FOOT:
            raise LimbTypeError(f'expected a {PymonkEnum.FOOT} parent limbs, got'
                                f' {parent_pymel_limb} of type '
                                f'{parent_limb_type}.')
        return parent_pymel_limb

    @property
    def foot_reverse_ik_anim(self):
        return self._recursive_get_foot_reverse_ik_anim(self.pymel_limb)

    def _recursive_get_first_parent_limb_of_type(self, pymel_limb, sought_type):
        """
        Return the first pymel_limbs instance of sought_type (assuming there
        is one.)
        :param pymel_limb:
        :type pymel_limb: PymelLimb
        :param sought_type:
        :type sought_type: str
        :return: PymelLimb instance
        :rtype: PymelLimb
        """
        if pymel_limb.otherType.get() == sought_type:
            return pymel_limb
        return self._recursive_get_first_parent_limb_of_type(
            pymel_limb.get_parent(), sought_type)

    @property
    def foot_reverse_ik_anim_offset_null(self):
        """
        Find the first parent foot limbs and return its ik_offset_null
        :return:
        :rtype:
        """
        foot_parent_limb = self._recursive_get_first_parent_limb_of_type(
            self.pymel_limb, PymonkEnum.FOOT)
        return foot_parent_limb.get_ik_offset_null()

    def _connect_swing_attrs(self):
        dv = self.DefaultValues
        tip_swing_attr = add_attr(self.foot_ik_anim, 'double',
                                  AttributesEnum.TIP_SWING,
                                  min_value=dv.MIN_ROT,
                                  max_value=dv.MAX_ROT)
        heel_swing_attr = add_attr(self.foot_ik_anim, 'double',
                                   AttributesEnum.HEEL_SWING,
                                   min_value=dv.MIN_ROT,
                                   max_value=dv.MAX_ROT)
        pm.connectAttr(tip_swing_attr, self.sole_tip_offset_locator.ry)
        pm.connectAttr(heel_swing_attr, self.sole_heel_offset_locator.ry)

    def _parent_followers_ik_handles(self):
        """
        Look through all follower limbs and parent their ik handle (if they
        have any) to the first controller.
        """
        for follower in self.pymel_limb.get_followers():
            try:
                ik_handles = follower.get_ik_handle_null()
            except Exception as e:
                LOGGER.warning(str(e))
                ik_handles = follower.get_ik_handles()
            if ik_handles:
                pm.select(cl=True)
                pm.parent(ik_handles, self.offset_locators[-1])
            self._connect_follower_ik_attr(follower)

    def _rig_foot_ik_anim(self):
        # self._parent_sole_controllers_to_foot_ik_anim()
        self._update_foot_ik_anim_shape()
        self._create_sole_attributes()
        self.positive_roll_attr = self._get_sign_condition_attr(self.roll_attr,
                                                                1)
        self.negative_roll_attr = self._get_sign_condition_attr(
            self.roll_anim_attr, 0)
        self._connect_roll_and_break_attrs()
        self._connect_bank_attr()
        self._connect_swing_attrs()

    def build(self):
        self._pre_build()
        self._init_builder()
        self._init_attributes()
        self._create_sole_anims()
        self._parent_followers_ik_handles()
        self._rig_foot_ik_anim()
        self._connect_ik_state()
        self._connect_all_parent_ik_controllers()
        self._create_or_update_limb_anim_set(anim_type_attributes=(AttributesEnum.IK_ANIMS,))
        self._post_build()
