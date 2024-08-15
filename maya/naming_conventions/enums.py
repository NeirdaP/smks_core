from smks_core.logging import LOGGER
from smks_core.maya.enums import MayaSides


class RiggingNodeType:
    """
    Enumeration of every custom rigging types used at Supamonks for rigging.
    Extends regular Maya classical concepts.
    """
    INPUT_BS = 'input_bs'
    OUTPUT_BS = 'output_bs'
    MODEL_LOC = 'model_loc'
    NULL = 'null'
    GROUP = 'group'
    LOC_UP = 'loc_up'
    POLE_VECTOR = 'pole_vector'
    SKIN_JOINT = 'skin_joint'
    BASE_JOINT = 'base_joint'
    SYS_CONTROLLER = 'sys_controller'
    FK_JOINT = 'fk_joint'
    IK_JOINT = 'ik_joint'
    SYSTEM_MSH = 'system_msh'
    SKIN_PROXY = 'skin_proxy'
    RIVET = 'rivet'
    BLENDSHAPE_NODE = 'blendShape_node'
    SELECTION_SET = 'selection_set'
    OBJECT_SET = 'object_set'
    # Pymonk
    LIMB = 'limb'
    GUIDE = 'guide'
    GUIDE_LOCK = 'guide_lock'

    # External
    BCS_NODE = 'bcs_node'


class SupaSides:
    CENTER = str(MayaSides.CENTER).lower()
    LEFT = str(MayaSides.LEFT).lower()
    RIGHT = str(MayaSides.RIGHT).lower()
    NONE = str(MayaSides.NONE).lower()
    EXPLICIT_CENTER = 'explicit_center'
    SPECIAL_CENTER = 'special_center'

    MIRROR_SIDES = LEFT, RIGHT
    EXTENDED_SIDES = list(MIRROR_SIDES) + [CENTER, ]

    @classmethod
    def get_mirror_side_name(cls, side):
        """
        Get the opposite side from given side name.
        :param side: side name
        :type side: str
        :return: opposite side name
        :rtype: str
        """
        try:
            assert isinstance(side, str), ('Expected a side name of type str, '
                                           f'got: {side} of type {type(side)}.')
            index = cls.MIRROR_SIDES.index(side)
            mirror_index = 1 - index
            return cls.MIRROR_SIDES[mirror_index]
        except ValueError as e:
            LOGGER.error(str(e))
            LOGGER.warning(f'{side} is not sided and will be returned  '
                           f'has a mirror side')
            return None

    @classmethod
    def get_ordered_sides(cls, side) -> list:
        """
        Return a list of all sides, with given side as first side always.
        :param side: side name to put first in the list.
        :type side: str
        :return: list of sides with given side as first index.
        :rtype: list
        """
        _side = side.lower()
        ordered_sides = cls.EXTENDED_SIDES
        ordered_sides.pop(ordered_sides.index(_side))
        ordered_sides.insert(0, _side)
        return ordered_sides

class CoreElement:
    """
    Enum listing core elements (especially for special_core_names property)
    """
    RIG_ROOT = 'rig_root'
    ASSET = 'asset'
    FIRST_CTRL = 'first_controller'
    SECOND_CTRL = 'second_controller'
    THIRD_CTRL = 'third_controller'
