from smks_core.utils.python import logging_tools
from smks_core.utils.maya import xforms


def get_closest_axis(item, ignore_axis=(0, 0, 0), target_world_axis=(0, 0, 1)):
    """
    return the axis that is the more aligned with given world_up_axis, that is
     not ignore_axis.
    """

    facing_ratios = xforms.get_facing_ratios(item, target_world_axis)
    LOGGER.debug('facing_ratios: {}'.format(facing_ratios))

    up_axis_ratios = []
    for axis, ratio in zip(ignore_axis, facing_ratios):
        if axis:
            up_axis_ratios.append(0)
        else:
            up_axis_ratios.append(ratio)
    LOGGER.debug('up_axis_ratios: {}'.format(up_axis_ratios))

    abs_ratios = [abs(_) for _ in up_axis_ratios]
    LOGGER.debug('abs_ratios: {}'.format(abs_ratios))

    most_facing_value = max(abs_ratios)
    LOGGER.debug('most_facing_value: {}'.format(most_facing_value))

    up_axis = []
    for ratio in up_axis_ratios:
        if abs(ratio) == most_facing_value:
            up_axis.append(ratio / abs(ratio))
        else:
            up_axis.append(0)
    LOGGER.debug('up_axis: {}'.format(up_axis))
    return up_axis
