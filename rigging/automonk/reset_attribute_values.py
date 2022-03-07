from smks_core.rigging import reset_attributes
from smks_core.logging import LOGGER, Indent
from smks_core.utils.maya import sets

ALL_ANIM_SET = 'all_anim_set'


def store_items_reset_attr_data():
    all_controllers = sets.get_set_members(ALL_ANIM_SET)
    LOGGER.info('Storing {} controllers reset attribute values...'.format(
        len(all_controllers)))
    reset_attributes.store_items_reset_attr_data(all_controllers)
