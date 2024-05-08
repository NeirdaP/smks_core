from abc import abstractmethod

from smks_core.maya.nodes import NodeType
from smks_core.maya.animation import FRAME
from .rigging_node_types import RiggingNodeTypes

from .naming_exceptions import (EmptyNameError, ItemTypeError,
                                AttributeTypeError, SpecialCoreNameError,
                                SetTypeError)
from .naming_exceptions import MultipleSidesError
from ..sides import MayaSides
from ...logging import LOGGER


class NamingConvention(object):

    class CoreElement:
        """
        Enum listing core elements (especially for special_core_names property)
        """
        RIG_ROOT = 'rig_root'
        ASSET = 'asset'
        FIRST_CTRL = 'first_controller'
        SECOND_CTRL = 'second_controller'
        THIRD_CTRL = 'third_controller'

    def __repr__(self):
        return repr(self.__class__.__name__)

    def __init__(self):
        # print('self: {}'.format(self))
        # print('NamingConvention: {}'.format(NamingConvention))
        if self is None:
            RuntimeError('Self is None')
        if NamingConvention is None:
            RuntimeError('NamingConvention ({}) is None'.format(
                NamingConvention))
        super(NamingConvention, self).__init__()
        self.verbose = False
        # self.name = 'abstract'
        self.default_type_particle = 'item'
        self.type = 'naming_convention'

    @property
    def valid_sides(self):
        """
        Property that holds an ordered list of valid sides
        :return: ordered list of valid sides
        :rtype: list
        """
        return list(self.sides.keys())

    @property
    def name(self):
        return self.__class__.__name__

    @property
    @abstractmethod
    def sides(self):
        """
        Returns a dict of naming convention valid side particle from given side
        :return: side particles dict for each valid side
        :rtype: dict
        """
        from collections import OrderedDict
        return OrderedDict([(None, ''),
                            (SupaSides.CENTER, ''),
                            (SupaSides.EXPLICIT_CENTER, 'c'),
                            (SupaSides.LEFT, 'l'),
                            (SupaSides.RIGHT, 'r')])

    @property
    @abstractmethod
    def types(self):
        """
        Returns a dict of name particle associated with each item type
        :return: mapping dict of item type based name particle
        :rtype: dict
        """
        return {FRAME                           : 'frame',
                NodeType.ADD_DOUBLE_LINEAR      : 'adl',
                NodeType.ARC_LENGTH_DIMENSION   : 'ald',
                NodeType.BLEND_COLORS           : 'bc',
                NodeType.BLENDSHAPE             : 'bs',
                NodeType.BEND                   : 'bend',
                NodeType.CAMERA                 : 'camera',
                NodeType.CONDITION              : 'cnd',
                NodeType.CONTROLLER             : 'anim',
                NodeType.CURVE_FROM_SURFACE_ISO : 'cfsi',
                NodeType.CURVE_INFO             : 'ci',
                NodeType.DISTANCE_BETWEEN       : 'dist',
                NodeType.FOLLICLE               : 'folShape',
                NodeType.IK_HANDLE              : 'ik',
                NodeType.JOINT                  : 'skin',
                NodeType.LATTICE                : 'ffd',
                NodeType.LOCATOR                : 'loc',
                NodeType.LOFT                   : 'loft',
                NodeType.MAKE_NURB_CIRCLE       : 'mnc',
                NodeType.MESH                   : 'msh',
                NodeType.MULT_DOUBLE_LINEAR     : 'mdl',
                NodeType.MULTIPLY_DIVIDE        : 'md',
                NodeType.NURBS_CURVE            : 'crv',
                NodeType.NURBS_SURFACE          : 'surf',
                NodeType.PLACED_2D_TEXTURE      : 'p2t',
                NodeType.PLUS_MINUS_AVERAGE     : 'pma',
                NodeType.POINT_ON_CURVE_NFO     : 'poci',
                NodeType.RAMP                   : 'ramp',
                NodeType.REVERSE_CURVE          : 'rcrv',
                NodeType.REBUILD_CURVE          : 'rc',
                NodeType.REMAP_VALUE            : 'rv',
                NodeType.REVERSE                : 'rvs',
                NodeType.REVERSE_SURFACE        : 'rs',
                NodeType.SET                    : 'set',
                NodeType.SET_RANGE              : 'sr',
                NodeType.SKIN_CLUSTER           : 'sc',
                NodeType.TRANSFORM              : '',
                NodeType.COMPOSE_MATRIX         : 'cm',
                NodeType.DECOMPOSE_MATRIX       : 'dm',
                NodeType.BLEND_MATRIX           : 'bm',
                RiggingNodeTypes.BASE_JOINT     : 'jnt',
                RiggingNodeTypes.SYS_CONTROLLER : 'ctrl',
                RiggingNodeTypes.BCS_NODE       : 'bcs_node',
                RiggingNodeTypes.BLENDSHAPE_NODE: 'bsNode',
                RiggingNodeTypes.FK_JOINT       : 'fk',
                RiggingNodeTypes.GROUP          : 'grp',
                RiggingNodeTypes.GUIDE          : 'guide',
                RiggingNodeTypes.GUIDE_LOCK     : 'guide_lock',
                RiggingNodeTypes.INPUT_BS       : 'input_bs',
                RiggingNodeTypes.IK_JOINT       : 'ik',
                RiggingNodeTypes.LIMB: 'limb',
                RiggingNodeTypes.LOC_UP: 'loc_up',
                RiggingNodeTypes.MODEL_LOC: 'mloc',
                RiggingNodeTypes.NULL: 'null',
                RiggingNodeTypes.OBJECT_SET: 'set',
                RiggingNodeTypes.OUTPUT_BS: 'output_bs',
                RiggingNodeTypes.POLE_VECTOR: 'pv',
                RiggingNodeTypes.RIVET: 'rvt',
                RiggingNodeTypes.SELECTION_SET: 'set',
                RiggingNodeTypes.SKIN_JOINT: 'skin',
                RiggingNodeTypes.SYSTEM_MSH: 'geo',
                RiggingNodeTypes.SKIN_PROXY: 'skin_proxy_geo'}

    @property
    @abstractmethod
    def attributes(self):
        """
        Returns a dict of attribute names for each specific rigging attribute
        :return: mapping dict of specific rigging attribute based name
        :rtype: dict
        """
        return {
            'reset': 'resetAttr',
            'skin': 'skin_dict',
            'multiply': 'mult',
            'roll': 'auto_roll',
            'ik_switch': 'ik',
            'rf_footRoll': 'footRoll',
            'rf_upDown': 'upDown',
            'rf_curl': 'curl',
            'rf_tipToe': 'tipToe',
            'rf_toesFlex': 'toesFlex',
            'rf_toesBend': 'toesBend',
            'rf_toesTwist': 'toesTwist',
            'rf_sides': 'sides',
            'rf_bank': 'bank',
            'rf_leftRight': 'leftRight',
        }

    @property
    def sets(self):
        """
        Returns a dict of set names for each specific rigging set
        :return: mapping dict of specific set names
        :rtype: dict
        """
        return {
            'all_controllers': 'all_anim_set',
        }

    @property
    def special_core_names(self):
        """
        :return: OrderedDict of defined special core names,
        ordered by depth (first is root)
        :rtype: OrderedDict
        """
        from collections import OrderedDict
        return OrderedDict([
            (self.CoreElement.RIG_ROOT, 'rig_root'),
            (self.CoreElement.ASSET, 'asset'),
            (self.CoreElement.FIRST_CTRL, 'position'),
            (self.CoreElement.SECOND_CTRL, 'traj'),
            (self.CoreElement.THIRD_CTRL, 'fly'),
        ])

    def get_dict_value(self, label, key, input_dict, valid):
        """
        Return the value associated to the given key from the given input_dict
        :param label: label associated with the given input_dict
        :type label: str
        :param key: dict key that should exist in given input_dict
        :type key: str
        :param input_dict: dict to get value from
        :type input_dict: dict
        :param valid: expected valid keys as a multi line string
        :type valid: str
        :return: value associated to the given key from the given input_dict
        :rtype: str
        """
        if key not in list(input_dict.keys()):
            raise KeyError(f'No definition of {label} \'{key}\' in {self.name} '
                           f'naming convention.\n{valid}')
        return input_dict.get(key)

    @staticmethod
    def get_printable_elements(elements_label, elements):
        """

        :param elements_label:
        :type elements_label:
        :param elements:
        :type elements:
        :return: multi line printable elements
        :rtype: str
        """
        valid_parts = ['Valid {}:'.format(elements_label), ]
        valid_parts.extend(elements)
        return_value = '\n    - '.join([str(_) for _ in valid_parts])
        return return_value

    def get_printable_valid_types(self):
        return self.get_printable_elements('Types', list(self.types.keys()))

    def get_printable_valid_type_parts(self):
        return self.get_printable_elements(
            'Type Parts', list(self.types.values()))

    def get_printable_valid_sides(self):
        return self.get_printable_elements('Sides', list(self.sides.keys()))

    def get_printable_valid_side_parts(self):
        return self.get_printable_elements(
            'Side Parts', list(self.sides.values()))

    def get_printable_valid_attributes(self):
        return self.get_printable_elements(
            'Valid Attributes', list(self.attributes.values()))

    def get_printable_valid_attribute_parts(self):
        return self.get_printable_elements(
            'Valid Attribute parts', list(self.attributes.values()))

    def get_printable_valid_sets(self):
        return self.get_printable_elements(
            'Valid Sets', list(self.sets.values()))

    @staticmethod
    def get_rules():
        rules = (
            'Naming Convention Rules:'
            'object function should always come last as a suffix (msh_grp)',
            'optional object side should always come first as a prefix '
            '(l_arm_skin)',
            'try to have only 3 name parts whenever possible using '
            'lowerCamelCase for the central part (r_foreArmArmor_anim)',
        )
        return '\n    - '.join(rules)

    def get_root_name(self):
        core_name = self.special_core_names.get(self.CoreElement.RIG_ROOT)
        return self.get_name(core_name=core_name, item_type='controller',
                             side=None, extra_part='')

    def get_first_controller_name(self):
        core_name = self.special_core_names.get(self.CoreElement.FIRST_CTRL)
        return core_name
        # return self.get_name(
        #     core_name=core_name, item_type='controller', side=None,
        #     extra_part='')

    def get_second_controller_name(self):
        core_name = self.special_core_names.get(self.CoreElement.SECOND_CTRL)
        # return self.get_name(
        #     core_name=core_name, item_type='controller', side=None,
        #     extra_part='')
        return core_name

    def get_third_controller_name(self):
        core_name = self.special_core_names.get(self.CoreElement.THIRD_CTRL)
        # return self.get_name(
        #     core_name=core_name, item_type='controller', side=None,
        #     extra_part='')
        return core_name

    def get_core_controllers(self):
        """
        :return: dict of main controllers, use CoreElement enum as keys
        :rtype: dict
        """
        from collections import OrderedDict
        controllers = OrderedDict()
        for key, value in list(self.special_core_names.items()):
            controllers[key] = self.get_name(core_name=value,
                                             item_type='controller',
                                             side='center', extra_part='')
        return controllers

    def get_side_particle(self, side):
        """
        :return: side text particle
        :rtype: str
        """
        if side == 'None':
            side = None
        if isinstance(side, str):
            side = side.lower()
        else:
            side = None
        return self.get_dict_value('side', side, self.sides,
                                   self.get_printable_valid_sides())

    def get_special_core_name(self, core_name):
        """
        :return: special_core_name if defined, otherwise core_name
        :rtype: str
        """
        try:
            return self.special_core_names.get(core_name, core_name)
        except KeyError:
            raise SpecialCoreNameError(f'Special core name: {core_name} is not '
                                       f'valid.')

    def get_item_type_particle(self, item_type):
        try:
            return self.get_dict_value('item_type', item_type, self.types,
                                       self.get_printable_valid_types())
        except KeyError:
            raise ItemTypeError(f'Item type: {item_type} is not valid.')

    def get_attr_type_particle(self, attr_type):
        try:
            return self.get_dict_value(
                'attribute_type', attr_type, self.attributes,
                self.get_printable_valid_attributes())
        except KeyError:
            raise AttributeTypeError(f'Attribute type: {attr_type} is not '
                                     f'valid.')

    def get_set_type_particle(self, set_type):
        try:
            return self.get_dict_value('set_type', set_type, self.sets,
                                       self.get_printable_valid_sets())
        except KeyError:
            raise SetTypeError(f'Set Type: {set_type} is not valid.')

    @abstractmethod
    def get_name(self, core_name, item_type, side=None, extra_part=''):
        """
        :return:
        :rtype: string
        """
        core_name = self.get_special_core_name(str(core_name))
        side_particle = self.get_side_particle(side)
        type_particle = self.get_item_type_particle(item_type)
        try:
            side = self.get_side(core_name)
        except EmptyNameError:
            side = 'center'
        side_prefix = f'{side}_'
        if core_name.startswith(side_prefix):
            core_name = core_name.replace(side_prefix, '')

        name_parts = [_f for _f in [side_particle, core_name, extra_part,
                                    type_particle] if _f]
        result_name = '_'.join(name_parts)
        return result_name

    def get_attr_name(self, att_type):
        """
        Return attribute name from given attribute type
        :return: attribute name
        :rtype: string
        """
        return self.get_attr_type_particle(att_type)

    def get_set_name(self, set_type):
        """
        Return set name from given set type
        :return: set name
        :rtype: string
        """
        return self.get_set_type_particle(set_type)

    def get_side(self, name):
        """
        Return a guessed side from given name.
        :param name: name from which guess the side from
        :type name: str
        :return: side name
        :rtype: str
        """
        if not isinstance(name, str):
            raise TypeError(f'Expected a name argument of type str, got: '
                            f'{type(name)}.')
        if not name:
            raise EmptyNameError(f'Expected a name argument, got: {name}')
        names = name.split('_')
        sides = []
        for n in names:
            sides.extend([key for key, value in list(self.sides.items())
                          if n == value])
        if len(sides) > 1:
            raise MultipleSidesError('More than one side has been found from '
                                     f'name "{name}".')
        return sides[0] if sides else None

    def get_core_name(self, name):
        """
        Return core name parts as a string, joined by _
        :param name:
        :type name: str
        :return:
        :rtype: str
        """
        core_parts = []
        for _ in name.split('_'):
            if _ not in list(self.sides.values()) and _ not in list(
                    self.types.values()):
                core_parts.append(_)

        if not core_parts:
            raise RuntimeError(f"Unable to get anything else than side or type "
                               f"parts from name: '{name}'")
        return '_'.join(core_parts)

    def get_type_part(self, name):
        """
        Get name part associated with given name
        :return: type part
        :rtype: string
        """
        type_parts = []
        for part in name.split('_'):
            if part not in list(self.sides.values()) and part in list(
                    self.types.values()):
                type_parts.append(part)

        if not type_parts:
            raise NameError(
                f'No valid type part could be found from name \'{name}\'.\n'
                f'{self.verbose * self.get_printable_valid_type_parts()}')

        if len(type_parts) > 1:
            print(f'Expected a single Type Part, got: {type_parts}. Using the '
                  f'last one only')
            type_parts = type_parts[-1:]

        return '_'.join(type_parts)

    def get_rf_attributes(self):
        return [self.attributes.get(_) for _ in self.attributes
                if _.startswith('rf_')]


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


def get_mirror_side_name(side):
    """
    Get the opposite side from given side name.
    :param side: side name
    :type side: str
    :return: opposite side name
    :rtype: str
    """
    return SupaSides.get_mirror_side_name(side)


def get_ordered_sides(side):
    """
    Return a list of all sides, with given side as first side always. This
    can be useful to deal with both sides in a specific order.
    :param side: side name to put first in the list.
    :type side: str
    :return: list of sides with given side as first index.
    :rtype: list
    """
    return SupaSides.get_ordered_sides(side)
