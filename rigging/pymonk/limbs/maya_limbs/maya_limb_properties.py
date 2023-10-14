from collections import OrderedDict

from smks_core.logging import LOGGER

from smks_core.naming_conventions import get_convention
from smks_core.rigging.pymonk.limbs.maya_limbs.maya_limb_connection_manager \
    import MayaLimbConnectionManager

from smks_core.rigging.pymonk.limbs.maya_limbs.pymel_limbs.pymel_limb_attributes import (
    AttributesEnum as Ae)
from smks_core.rigging.pymonk.limbs.maya_limbs.pymel_limbs.pymel_limb_exceptions import (
    PymelLimbMultiAttributeError, MissingPymelLimbAttributeError, BaseGuideError, TipGuideError,
    UpGuideError, ExistingRootError)

from smks_core.rigging.pymonk.settings.pymonk_enum import PymonkEnum


class MayaLimbProperties(MayaLimbConnectionManager):
    """
    Class that controls a Maya PymelLimb (considered a model)
    """
    @classmethod
    def _recursively_get_root_limb(cls, limb):
        """
        Recursively return the highest limbs of type root of the chain
        (Bottom-up method)
        :param limb:
        :type limb:
        :return:
        :rtype:
        """
        assert isinstance(limb, MayaLimbProperties), (f'Expected a limb of type '
                                                      f'{MayaLimbProperties}, got : {type(limb)}.')
        parent = limb.parent
        if parent is None and limb.type == PymonkEnum.ROOT:
            return limb
        return cls._recursively_get_root_limb(parent)

    def __init__(self):
        super().__init__()

    @property
    def type(self):
        if self.model is None:
            return None
        return self.model.otherType.get()

    @property
    def color(self):
        return self.model.color.get()

    def _make_sure_root_is_unique(self, is_root):
        """
        Check of required limb_models is of type root and if no other root
        exists.
        :param is_root: True if trying to create a new root, or False otherwise.
        :type is_root: bool
        :raises:
            ExistingRootError: if a root PymelLimb already exist in the scene.
        """
        if is_root and self.root.model:
            raise ExistingRootError('Only one single Asset Root can exist '
                                    'in a scene.')

    @property
    def root(self):
        """
        :return: root maya limbs
        :rtype: MayaLimb
        """
        return self._recursively_get_root_limb(self)

    @property
    def parent(self):
        parent_model = self.get_parent_model()
        return self.__class__(parent_model) if parent_model else None

    @property
    def children(self):
        return tuple(self._LIMB_TYPE(model_child) for model_child in self.get_children_models())

    @property
    def global_index(self):
        return self.get_attribute_value(Ae.GLOBAL_INDEX)

    @property
    def segments(self):
        return self.get_attribute_or_default_value(Ae.SEGMENTS)

    @property
    def side(self):
        """
        Return Enum label associated with current side enum index
        :return: Side Name (Left, Right, Center, None)
        :rtype: str, unicode or None
        """
        side_attr = self.model.side
        enum_dict = side_attr.getEnums()
        current_index = side_attr.get()
        side_name = enum_dict.get(current_index)
        return side_name.lower() if side_name != 'None' else None

    @property
    def increment(self):
        return self.get_attribute_value(Ae.INCREMENT)

    @increment.setter
    def increment(self, value):
        self.model.set_locked_attribute(Ae.INCREMENT, value)

    @property
    def label(self):
        core_name = self.model.otherType.get()
        increment = self.increment
        increment = str(increment) if increment else ''
        return f'{core_name}{increment}'

    @property
    def direction(self):
        return self.get_attribute_or_default_value(Ae.DIRECTION)

    @direction.setter
    def direction(self, value):
        self.model.set_locked_attribute(Ae.DIRECTION, value)

    @property
    def up_direction(self):
        return self.get_attribute_or_default_value(Ae.UP_DIRECTION)

    @up_direction.setter
    def up_direction(self, value):
        self.model.set_locked_attribute(Ae.UP_DIRECTION, value)

    @property
    def length(self):
        return self.get_attribute_or_default_value(Ae.LENGTH)

    @length.setter
    def length(self, value):
        self.model.set_locked_attribute(Ae.LENGTH, value)

    @property
    def graph_position(self):
        return self.get_attribute_or_default_value(Ae.GRAPH_POSITION)

    @graph_position.setter
    def graph_position(self, value):
        self.model.set_locked_attribute(Ae.GRAPH_POSITION, value)

    @property
    def graph_offset(self):
        return self.get_attribute_or_default_value(Ae.GRAPH_OFFSET)

    @graph_offset.setter
    def graph_offset(self, value):
        self.model.set_locked_attribute(Ae.GRAPH_OFFSET, value)

    @property
    def graph_direction(self):
        return self.get_attribute_or_default_value(Ae.GRAPH_DIRECTION)

    @graph_direction.setter
    def graph_direction(self, value):
        self.model.set_locked_attribute(Ae.GRAPH_DIRECTION, value)

    @property
    def secondary_graph_direction(self):
        return self.get_attribute_or_default_value(Ae.SECONDARY_GRAPH_DIRECTION)

    @property
    def add_fk(self):
        return self.get_attribute_or_default_value(Ae.ADD_FK)

    @property
    def add_ik(self):
        return self.get_attribute_or_default_value(Ae.ADD_IK)

    @property
    def add_ribbon(self):
        return self.get_attribute_or_default_value(Ae.ADD_RIBBON)

    @property
    def add_ik_spline(self):
        return self.get_attribute_or_default_value(Ae.ADD_IK_SPLINE)

    @property
    def naming_convention_name(self):
        return self.model.naming_convention_name.get()

    @property
    def naming_convention(self):
        return get_convention(self.naming_convention_name)

    @property
    def followers(self):
        try:
            return self.get_elements(Ae.FOLLOWERS)
        except PymelLimbMultiAttributeError as e:
            return []

    @property
    def fk_attr(self):
        return self.get_attribute(Ae.FK)

    @property
    def ik_attr(self):
        return self.get_attribute(Ae.IK)

    @property
    def options_table(self):
        return OrderedDict([('fk', self.add_fk),
                            ('ik', self.add_ik),
                            ('ribbon', self.add_ribbon),
                            ('ik_spline', self.add_ik_spline)])

    @property
    def options(self):
        return self.options_table.values()

    @property
    def true_options(self):
        """
        :return: dict with only the limb options that are set to True.
        :rtype: dict
        """
        true_options = {key: value for key, value
                        in self.options_table.items() if value is True}
        return true_options

    @property
    def sub_parts(self):
        """
        Return the actual sub parts that emanates from the true_options.
        For instance when Ribbon is True, then both leader and follower
        controllers are to be created which represents two separated types of
        sub parts.
        :return: dict of sub parts, based on true_options.
        :rtype: OrderedDict
        """
        sub_parts = OrderedDict()
        true_options = self.true_options
        for key, value in true_options.items():
            if key in (Ae.RIBBON, Ae.IK_SPLINE):
                if value:
                    sub_parts[Ae.LEADER] = self.leader_anims
                    sub_parts[Ae.FOLLOWER] = self.follower_anims
            elif key == Ae.FK and value:
                sub_parts[key] = self.fk_anims
            elif key == Ae.IK and value:
                sub_parts[key] = self.ik_anims
        return sub_parts

    #  __          __   ___  __
    # / _` |  | | |  \ |__  /__`
    # \__> \__/ | |__/ |___ .__/
    @property
    def guides_grp(self):
        return self.root.get_element(Ae.GUIDES_GRP)

    @property
    def up_guide(self):
        return self.get_element(Ae.UP_GUIDE)

    @property
    def tip_guide(self):
        return self.get_element(Ae.TIP_GUIDE)

    @property
    def guides(self):
        return self.get_elements(Ae.GUIDES)

    @property
    def base_guide(self):
        try:
            base_guide = self.get_element(Ae.BASE_GUIDE)
            if not base_guide:
                raise BaseGuideError(f'Limb {self} does not have any base '
                                     f'guide.')
            return base_guide
        except MissingPymelLimbAttributeError as e:
            LOGGER.warning(str(e))
            raise BaseGuideError(str(e))

    @property
    def split_guides(self):
        base_guide = self.base_guide
        try:
            tip_guide = self.tip_guide
        except TipGuideError as e:
            LOGGER.warning(str(e))
            tip_guide = None
        try:
            up_guide = self.up_guide
        except UpGuideError as e:
            LOGGER.warning(str(e))
            up_guide = None

        return [guide for guide in self.guides
                if guide not in (base_guide, tip_guide, up_guide)]

    #  __     __
    # |__) | / _`
    # |  \ | \__>
    @property
    def tip_joint(self):
        return self.root.get_element(Ae.TIP_JOINT)

    @property
    def anims(self):
        anims = []
        for anim_group in (self.fk_anims,
                            self.ik_anims,
                            self.leader_anims,
                            self.follower_anims):
            if anim_group:
                anims += anim_group
        return anims

    @property
    def fk_anims(self):
        return self.get_elements(Ae.FK_ANIMS)

    @property
    def ik_anims(self):
        return self.get_elements(Ae.IK_ANIMS)

    @property
    def leader_anims(self):
        return self.get_elements(Ae.LEADER_ANIMS)

    @property
    def follower_anims(self):
        return self.get_elements(Ae.FOLLOWER_ANIMS)

    @property
    def graph_direction_x(self):
        return self.graph_direction[0]

    @property
    def graph_direction_y(self):
        return self.graph_direction[1]

    def get_axis_units(self, absolute_graph_direction):
        """
        :param absolute_graph_direction: 1 for graph direction, 0 if not.
        :type absolute_graph_direction: int
        :return: amount of units based on limb settings such as amount of anim
        controllers, guides, or segments.
        :rtype: int
        """
        assert absolute_graph_direction in (0, 1), 'Expected either 0 or 1 as '\
                                          'graph_direction.'
        if absolute_graph_direction:
            if self.anims:
                anims_amount = max(len(self.fk_anims), len(self.ik_anims),
                                   len(self.leader_anims),
                                   len(self.follower_anims))
                return anims_amount

            # if self.guides:
            #     guides_amount = len(self.guides)
            #     return guides_amount

            return self.segments
        else:
            options_sum = max(len(self.sub_parts), 1)
            return options_sum

    def get_x_units(self):
        return self.get_axis_units(abs(self.graph_direction_x))

    def get_y_units(self):
        return self.get_axis_units(abs(self.graph_direction_y))

    #
    #  /\  |\ | |  |\/|
    # /~~\ | \| |  |  |
    #
    @property
    def fk(self):
        return self.fk_attr.get()

    @fk.setter
    def fk(self, state):
        self.ik_attr.set(1 - state)

    @property
    def ik(self):
        return self.ik_attr.get()

    @ik.setter
    def ik(self, state):
        self.ik_attr.set(state)

    @property
    def ik_joints(self):
        return self.get_elements(Ae.IK_JOINTS)

    @property
    def ik_base_anim(self):
        return self.get_element(Ae.IK_BASE_ANIM)

    @property
    def ik_base_snap(self):
        return self.get_element(Ae.IK_BASE_SNAP)

    @property
    def fk_pv(self):
        return self.get_element(Ae.FK_PV)

    @property
    def ik_pv(self):
        return self.get_element(Ae.IK_PV_ANIM)
