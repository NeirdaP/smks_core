"""Rigging Name Module."""
from typing import List, Optional

import maya.cmds as mc
import maya.mel as mel

from smks_core.src.linguistics.naming_conventions.naming_convention import \
    NamingConvention
# from smks_core.src.linguistics.naming_conventions import \
#     NamingConvention
from smks_core.src.logging.utils import get_
from smks_core.src.logging.constants import SPACE
from smks_core.src.logging.singletons import LOGGER
# from smks_core.src.maya import split_name_to_digits
from smks_core.src.maya.naming_conventions.constants import (
    DEFAULT_NAMING_CONVENTION)
from smks_core.src.maya.nodes.naming.utils import split_name_to_digits
from smks_core.src.maya.pymel.virtual_instances.get import get_pymel_item


def get_item_side(item, naming_convention=DEFAULT_NAMING_CONVENTION):
    """Return item side."""
    # if '_' not in str(item):
    #     LOGGER.error("Given item ('{}') has no '_' in its name.".format(item))
    #     return None
    # item_short_name = naming.get_item_short_name(item)
    # splits = item_short_name.split('_')
    # return splits[SIDE_INDEX]
    pymel_item = get_pymel_item(item)
    normalized_side = naming_convention.get_side_from_name(
        pymel_item.nodeName(stripNamespace=True))
    return naming_convention.get_side_particle(normalized_side)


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


def get_reset_attr_name(naming_convention=DEFAULT_NAMING_CONVENTION):
    return naming_convention.get_attr_name('reset')


def get_skin_attr_name(naming_convention=DEFAULT_NAMING_CONVENTION):
    return naming_convention.get_attr_name('skin')


def get_mult_attr_name(naming_convention=DEFAULT_NAMING_CONVENTION):
    return naming_convention.get_attr_name('multiply')


def get_roll_attr_name(naming_convention=DEFAULT_NAMING_CONVENTION):
    return naming_convention.get_attr_name('roll')


def get_global_anim_selection_set_name(
        naming_convention: NamingConvention=DEFAULT_NAMING_CONVENTION):
    return naming_convention.get_set_name('all_controllers')


def get_default_cam_name(naming_convention=None):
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


def _get_parent_name_parts_from_digits(name_parts: List[str]) -> List[str]:
    """
    Get parent name from digits
    Args:
        name_parts:

    Returns:
        list of non-numeric and numeric (reduced by 1) sequences from given
        name parts.
    """
    parent_name_parts = []
    for part in name_parts:
        if part.isdigit():
            digit = int(part)
            LOGGER.info(f'{get_(2)}digit: {digit}')

            if digit > 0:
                LOGGER.info(f'{get_(3)}looking for parent digit...')
                parent_digit = '{:02d}'.format(digit - 1)
                LOGGER.info(f'{get_(4)}parent_digit: {parent_digit}')
                parent_name_parts.append(parent_digit)
            else:
                parent_name_parts.append(part)
        else:
            parent_name_parts.append(part)

    LOGGER.info(f'{get_(0)}parent_name_parts: {parent_name_parts}')
    return parent_name_parts


def get_parent_name_from_digits(name: str) -> Optional[str]:
    """
    Args:
        name:

    Returns:
        parent name guessed from digits reduction (-1)
    """
    name_parts = split_name_to_digits(name)

    parent_name_parts = _get_parent_name_parts_from_digits(name_parts)

    if name_parts != parent_name_parts:
        return ''.join(parent_name_parts)
    return None
