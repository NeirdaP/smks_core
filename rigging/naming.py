"""Rigging Name Module."""
import maya.cmds as mc
import maya.mel as mel
from smks_core.logging import LOGGER, SPACE, Indent
from smks_core.utils.maya import naming
from . import lib
from smks_core.naming_conventions._abstract_naming_convention import \
    NamingConvention
# from smks_core.naming_conventions import SUPAMONKS_NAMING_CONVENTION
# from smks_core.naming_conventions import RABBIDS_NAMING_CONVENTION
from smks_core.naming_conventions import DEFAULT_NAMING_CONVENTION


def get_item_side(item):
    """Return item side."""
    if '_' not in str(item):
        LOGGER.error("Given item ('{}') has no '_' in its name.".format(item))
        return None
    item_short_name = naming.get_item_short_name(item)
    splits = item_short_name.split('_')
    return splits[lib.SIDE_INDEX]


def rename_particle(old, new, relative_to='|'):
    items_to_rename = mc.ls(
        '*{}*'.format(relative_to, old), type='transform', long=True)
    amount = len(items_to_rename)
    LOGGER.debug('Renamming {} items...'.format(amount))
    items_renamed = []
    for n, item in enumerate(items_to_rename):
        LOGGER.debug('{}- {}'.format(SPACE, item))
        old_long_name_parts = item.split('|')
        old_short_name = old_long_name_parts[-1]

        new_long_name_parts = list(old_long_name_parts)

        old_short_name_parts = old_short_name.split('_')
        new_short_name_parts = list(old_short_name_parts)
        for i, part in enumerate(new_short_name_parts):
            if part == old:

                new_short_name_parts[i] = new
                # items_renamed.append('_'.join(name_parts))
        new_long_name_parts[-1] = '_'.join(new_short_name_parts)

        new_name = '|'.join(new_long_name_parts)
        LOGGER.debug('{}Renaming {}'.format(SPACE * 2, old_short_name))
        LOGGER.debug('{}old: {}'.format(SPACE * 3, item))
        LOGGER.debug('{}into'.format(SPACE * 3))
        LOGGER.debug('{}new: {}'.format(SPACE * 3, new_name))
        items_to_rename[n] = mc.rename(item, new_name)

    LOGGER.debug('Renammed {}/{} controllers.'.format(
        amount, len(items_renamed)))


def get_reset_attr_name(naming_convention=None):
    # return lib.get_naming_convention(naming_fashion).get('attribute').get(
    #     'reset')
    if naming_convention is None:
        naming_convention = DEFAULT_NAMING_CONVENTION
    return naming_convention.get_attr_name('reset')


def get_skin_attr_name(naming_convention=None):
    # return lib.get_naming_convention(naming_fashion).get('attribute').get(
    #     'skin')
    if naming_convention is None:
        naming_convention = DEFAULT_NAMING_CONVENTION
    return naming_convention.get_attr_name('skin')


def get_mult_attr_name(naming_convention=None):
    # return lib.get_naming_convention(naming_fashion).get('attribute').get(
    #     'multiply')
    if naming_convention is None:
        naming_convention = DEFAULT_NAMING_CONVENTION
    return naming_convention.get_attr_name('multiply')


def get_roll_attr_name(naming_convention=None):
    # return lib.get_naming_convention(naming_fashion).get('attribute').get(
    #     'roll')
    if naming_convention is None:
        naming_convention = DEFAULT_NAMING_CONVENTION
    return naming_convention.get_attr_name('roll')


def get_global_anim_selection_set_name(naming_convention=None):
    # return lib.get_naming_convention(naming_fashion).get('set').get(
    #     'all_controllers')
    if naming_convention is None:
        naming_convention = DEFAULT_NAMING_CONVENTION
    return naming_convention.get_set_name('all_controllers')


def get_default_cam_name(naming_convention=None):
    # return lib.get_naming_convention(naming_fashion).get('item_type').get(
    #     'camera')
    if naming_convention is None:
        naming_convention = DEFAULT_NAMING_CONVENTION
    return naming_convention.get_name('', 'camera')


def rename_hik(char, name):
    """Rename HumanIK Character definition and connected Nodes."""
    char = mc.ls(char, type="HIKCharacterNode")
    if not char:
        raise RuntimeError(
            'No HumanIK Character named {} exists in the scene'.format(char))
    # rename HIKCharacterNode
    new_name = mc.rename(char, name)
    # rename Character
    mel.eval('hikSetCurrentCharacter("{}");'.format(new_name))
    mel.eval('hikRenameConnectedNodes("{}","{}");'.format(new_name, char))


# def get_null_name(core_name):
#     return '_'.join(filter(None, [type_particle, core_name, side_particle]))


def check_convention(naming_convention):
    """
    :param naming_convention: Naming Convention instance
    :return: True if given naming_convention is a valid naming convention
    :rtype: bool
    """
    LOGGER.debug('Checking naming_convention: {}...'.format(
        naming_convention))
    LOGGER.debug('{}type(naming_convention): {}'.format(
        SPACE, type(naming_convention)))
    LOGGER.debug(
        '{}isinstance(naming_convention, NamingConvention): {}'
        .format(SPACE, isinstance(naming_convention, NamingConvention)))
    if not isinstance(naming_convention, NamingConvention):
        raise TypeError(
            '{}naming_convention {} is not of a valid type.\n'
            'Please use a naming convention that inherits from class:\n{}'
            .format(
                naming_convention, NamingConvention.name, NamingConvention))
    return True


def get_parent_name_parts_from_digits(name_parts, indent=0):
    """
    Get parent name from digits
    :param name: maya name (string)
    :return: list of non-numeric and numeric (reduced by 1) sequences from
    given name
    :rtype: list
    """
    ind = Indent(indent)
    parent_name_parts = []
    for part in name_parts:
        if part.isdigit():
            digit = int(part)
            LOGGER.info('{}digit: {}'.format(SPACE * (2 + indent), digit))

            if digit > 0:
                LOGGER.info('{}looking for parent digit...'.format(
                    ind.nt(3)))
                parent_digit = '{:02d}'.format(digit - 1)
                LOGGER.info('{}parent_digit: {}'.format(
                    ind.nt(4), parent_digit))
                parent_name_parts.append(parent_digit)
            else:
                parent_name_parts.append(part)
        else:
            parent_name_parts.append(part)

    LOGGER.info('{}parent_name_parts: {}'.format(
        SPACE * (0 + indent), parent_name_parts))
    return parent_name_parts


def get_parent_name_from_digits(name):
    """
    :return: parent name guessed from digits reduction (-1)
    :rtype: string
    """
    name_parts = naming.split_name_to_digits(name)

    parent_name_parts = get_parent_name_parts_from_digits(name_parts)

    if name_parts != parent_name_parts:
        return ''.join(parent_name_parts)
    return None
