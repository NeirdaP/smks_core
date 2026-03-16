from smks_core.src.smks_utils.logging import LOGGER


def get_name_without_suffix(name, suffix):
    index = name.find(suffix)
    if index > -1:
        return name[:index]
    else:
        LOGGER.warning("Unable to find suffix '{suffix}' in string '{name}'")
        return name


def get_matching_target_item(item, target_suffix='_new_loc'):
    target_item = item + target_suffix
    return target_item


def get_matching_item_to_snap(item, target_suffix='_new_loc'):
    item_to_snap = get_name_without_suffix(item, target_suffix)
    return item_to_snap
