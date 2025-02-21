from smks_core.src.maya.nodes.xforms.pymel import get_facing_ratios


def get_closest_axis(item, ignore_axis=(0, 0, 0), target_world_axis=(0, 0, 1)):
    """
    return the axis that is:
    - the most aligned with given world_up_axis
    - AND different from ignore_axis.
    """

    facing_ratios = get_facing_ratios(item, target_world_axis)

    up_axis_ratios = []
    for axis, ratio in zip(ignore_axis, facing_ratios):
        if axis:
            up_axis_ratios.append(0)
        else:
            up_axis_ratios.append(ratio)

    abs_ratios = [abs(_) for _ in up_axis_ratios]

    most_facing_value = max(abs_ratios)

    up_axis = []
    for ratio in up_axis_ratios:
        if abs(ratio) == most_facing_value:
            up_axis.append(ratio / abs(ratio))
        else:
            up_axis.append(0)
    return up_axis
