from maya import cmds

from smks_core.src.maya.naming_conventions.supamonks import (
    ANIMATION_CONTROLLERS_SET)
from smks_core.src.smks_utils.logging.constants import SPACE
from smks_core.src.smks_utils.logging import LOGGER, get_
from smks_core.src.smks_utils.linguistics import plural

from smks_core.src.maya.get_type_objects import get_items_of_type
from smks_core.src.maya.core.nodes.naming.utils import (
    get_items_from_name_pattern)


def create_set(
        pattern, set_name='new_auto_set#', fill_existing=False,
        delete_old=False):
    LOGGER.debug("Creating set named '{}'...".format(set_name))
    set_members = cmds.ls(pattern)
    if not set_members:
        raise NameError('No item matches pattern {}'.format(pattern))
    if cmds.objExists(set_name):
        if delete_old:
            cmds.delete(set_name)
        else:
            existing_members = cmds.sets(set_name, q=True)

            if len(existing_members) != len(set_members):
                LOGGER.warning(
                    'existing_members ({}) and set_members ({}) have different'
                    ' lengths'.format(len(existing_members), len(set_members)))
            if fill_existing:
                LOGGER.info('set_members ({}): {}'.format(
                    len(set_members), set_members))
                difference = set(set_members).difference(set(existing_members))
                if not difference:
                    LOGGER.warning('No difference item were found.')

                if len(difference) != len(set_members):
                    LOGGER.info(
                        'Adding {} difference items from {} set_members'
                        .format(len(difference), len(set_members)))
                cmds.sets(difference, addElement=set_name)
                return set_name

    new_set = cmds.sets(set_members, name=set_name)
    if new_set:
        if new_set != set_name:
            LOGGER.warning(
                "A set named '{}' already exists. New created set is named "
                "'{}' instead.".format(set_name, new_set))
        LOGGER.debug(
            "Successfully created set  '{}'  with  {}  limbs."
            .format(new_set, len(set_members)))
    return new_set


def create_pattern_set(
        name_pattern, set_name='new_auto_set#', remove_name_pattern=None,
        fill_existing=False, delete_old=False, indent=0):
    LOGGER.debug("{}Creating pattern set with set_name '{}'".format(
        SPACE * indent, set_name))
    LOGGER.debug("{}name_pattern '{}'".format(
        SPACE * (indent + 1), name_pattern))
    LOGGER.debug("{}remove_name_pattern '{}'".format(
        SPACE * (indent + 1), remove_name_pattern))

    items_from_pattern = get_items_from_name_pattern(name_pattern)

    LOGGER.debug(f'{get_(indent + 1)}{len(items_from_pattern)} limbs found '
                 f'from name_pattern')
    set_limbs = list(items_from_pattern)
    if remove_name_pattern:
        unwanted_items = get_items_from_name_pattern(remove_name_pattern)
        if unwanted_items:
            LOGGER.debug(f'{get_(indent+2)}{len(unwanted_items)} '
                         f'unwanted_items found from remove_name_pattern.')
            for unwanted_item in unwanted_items:
                LOGGER.debug(f'{get_(indent + 3)}- {unwanted_item}')

            set_limbs = [
                item for item in items_from_pattern
                if item not in unwanted_items
            ]

    LOGGER.debug(
        '{}set_limbs ({}): '.format(SPACE * indent, len(set_limbs)))
    for limb in set_limbs:
        LOGGER.debug('{}- {}'.format(SPACE * (indent + 1), limb))

    new_set = create_set(
        set_limbs, set_name=set_name, fill_existing=fill_existing,
        delete_old=delete_old)
    LOGGER.debug(f'{get_(indent)}{new_set=}')
    return new_set


def create_suffix_sets(suffixes: list, global_set: bool=False, indent: int=0):
    """
    for each given input suffix in suffixes list, creates a selection set based
    on name pattern and groups all created sets into a global 'all_anim_set'.
    """
    suffix_sets = {}
    for suffix in suffixes:
        set_name = '_'.join([suffix, 'set'])
        kwargs = {
            'remove_name_pattern': None,
            'fill_existing': True,
            'delete_old': False
        }
        new_set = create_pattern_set(f'*_{suffix}', set_name=set_name,
                                     **kwargs)
        if cmds.sets(new_set, q=True):
            suffix_sets[suffix] = new_set
        else:
            LOGGER.debug(
                "{}Newly created set '{}' is empty and will be automatically "
                "deleted.".format(SPACE * indent, new_set))
            cmds.delete(new_set)
    LOGGER.debug('{}Created {} new set{}'.format(
        SPACE * indent, len(suffix_sets), plural(suffix_sets)))

    # if global_set:
    #     all_anim_set = cmds.sets(new_sets, name=lib.GLOBAL_ANIM_SELECTION_SET)
    #     return [all_anim_set]
    # else:
    #     return new_sets
    return suffix_sets


def create_type_set(
        item_type, set_name='new_auto_set#', remove_name_pattern=None,
        fill_existing=False, delete_old=False):
    LOGGER.debug("Creating type set with set_name '{}'".format(set_name))
    LOGGER.debug("{}item_type: '{}'".format(SPACE, item_type))
    LOGGER.debug("{}remove_name_pattern '{}'".format(
        SPACE, remove_name_pattern))

    items_from_pattern = get_items_of_type(shape_type=item_type)

    LOGGER.debug(
        '{} limbs found from item_type'.format(len(items_from_pattern)))
    set_limbs = list(items_from_pattern)
    LOGGER.debug('set_limbs ({}): '.format(len(set_limbs)))

    for limb in set_limbs:
        LOGGER.debug('    {}'.format(limb))

    new_set = create_set(
        set_limbs, set_name=set_name, fill_existing=fill_existing,
        delete_old=delete_old)
    LOGGER.debug('new_set: {}'.format(new_set))
    return new_set


class SelectionSetsBuilder(object):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._sides = ('clr')
        self._suffixes = ('anim', )
        self._patterns_dict = {
            'arm': (
                'clavicle',
                'arm',
                'hand',
                'finger',
            ),
            'leg': ('leg', 'foot'),
            'spine': ('lowerBody', 'midBody', 'upperBody'),
            'head': ('lowerNeck', 'midNeck', 'upperNeck', 'head')
        }
        self._set_name_suffix = 'anim_set'
        self.all_anim_set = None
        self.suffix_sets = None

    @property
    def suffixes(self):
        return self._suffixes

    @property
    def sides(self):
        return self._sides

    @property
    def sub_sides(self):
        return self._sub_sides

    @property
    def sub_limbs(self):
        return self._sub_limbs

    @property
    def created_sets(self):
        created_sets = []
        created_sets += list(self.suffix_sets.values())
        created_sets += self.limb_sets
        return created_sets

    @property
    def set_name_suffix(self):
        return self._set_name_suffix

    @staticmethod
    def get_members_from_pattern(limb_pattern_parts, indent=0):
        limb_pattern = '_'.join(limb_pattern_parts)
        LOGGER.debug('{}Searching with limb_pattern: {}'.format(
            SPACE * indent, limb_pattern))
        members = cmds.ls(limb_pattern)
        amount = 0
        if members:
            amount = len(members)
        LOGGER.debug('{}Found {} members'.format(
            SPACE * (indent + 1), amount))
        return members

    def create_all_anim_set(self):
        self.all_anim_set = cmds.sets(self.created_sets,
                                      name=ANIMATION_CONTROLLERS_SET)

    def create_suffix_sets(self):
        self.suffix_sets = create_suffix_sets(self.suffixes)

    def get_limb_patterns(self, side, limb, indent=0):
        limb_patterns = []
        for sub_limb in self.sub_limbs.get(limb):
            LOGGER.debug('{}- {}'.format(SPACE * (indent + 2), sub_limb))
            for suffix in self.suffixes:
                sub_pattern_parts = ['{}*'.format(sub_limb), suffix]
                if side:
                    sub_pattern_parts.insert(0, side)
                sub_sides = self.sub_sides.get(limb, [])
                if sub_sides:
                    for sub_side in sub_sides:
                        side_pattern_parts = list(sub_pattern_parts)
                        if sub_side is not None:
                            side_pattern_parts.insert(0, sub_side)
                        side_pattern = '_'.join(side_pattern_parts)
                        limb_patterns.append(side_pattern)
                else:
                    sub_pattern = '_'.join(sub_pattern_parts)
                    limb_patterns.append(sub_pattern)
        return limb_patterns

    def create_character_sets(self, indent=0):
        LOGGER.debug('{}Creating character sets...'.format(SPACE * indent))

        self.create_suffix_sets()

        self.limb_sets = []
        for limb in list(self.sub_limbs.keys()):
            LOGGER.debug('{}- limbs: {}'.format(SPACE * (indent + 1), limb))
            for side in self.sides.get(limb, ['', ]):
                LOGGER.debug('{}- side: {}'.format(
                    SPACE * (indent + 2), side))
                limb_patterns = self.get_limb_patterns(side, limb)
                LOGGER.debug('{}limb_patterns: {}'.format(
                    SPACE * (indent + 3), limb_patterns))
                set_members = cmds.ls(limb_patterns)
                LOGGER.debug('{}set_members: {}'.format(
                    SPACE * (indent + 4), set_members))
                if set_members:
                    set_name_parts = [limb, self.set_name_suffix]
                    if side:
                        set_name_parts.insert(0, side)
                    new_set = cmds.sets(set_members, n='_'.join(set_name_parts))
                    for suffix_set in list(self.suffix_sets.values()):
                        cmds.sets(set_members, remove=suffix_set)
                    self.limb_sets.append(new_set)

        self.create_all_anim_set()
        LOGGER.debug('{}self.all_anim_set: {}'.format(
            SPACE * indent, self.all_anim_set))
        return self.all_anim_set
