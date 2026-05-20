# Maya
from maya import cmds

# Core - Utils
from smks_core.src.smks_utils.logging import LOGGER, SPACE
from smks_core.src.smks_utils.maths import Vector3

# Local Imports
from .decorators import undoable
from .maths_utils import get_facing_ratios
from .nodes.utils import set_item_display_type
from .nodes.transform_utils import get_world_matrix


def run_maya_script(command_string: str):
    """
    Execute given command_string as a python script using maya.cmds.
    Args:
        command_string:
    """
    LOGGER.info('Running script...')
    LOGGER.info("# Start #")
    print(command_string)
    LOGGER.info('# End #')
    cmds.python(command_string)


@undoable
def set_items_display_type(items, value=0, ignore_disabled=True, force=False,
                           ignore_connected=False):
    """Set given items' display type to new_value."""
    for item in items:
        LOGGER.debug(f'{SPACE}- {item}')
        shapes = cmds.listRelatives(item, shapes=True, fullPath=True)
        if shapes:
            for shape in shapes:
                LOGGER.debug(f'{SPACE * 2}- {shape}')
                set_item_display_type(
                    shape, value,
                    ignore_disabled=ignore_disabled,
                    force=force, ignore_connected=ignore_connected)
        else:
            set_item_display_type(
                item, value,
                ignore_disabled=ignore_disabled,
                force=force, ignore_connected=ignore_connected)


def get_maya_version() -> int:
    return int(cmds.about(version=True).split(' ', 1)[0])


def get_closest_axis(item: str,
                     ignore_axis=Vector3(0, 0, 0),
                     target_world_axis=Vector3(0, 0, 1)):
    """
    return the axis that is:
    - the most aligned with given world_up_axis
    - AND different from ignore_axis.
    """
    LOGGER.info(f'item: {item}')
    LOGGER.info(f'ignore_axis: {ignore_axis}')
    LOGGER.info(f'target_world_axis: {target_world_axis}')

    matrix = get_world_matrix(item)
    facing_ratios = get_facing_ratios(matrix, target_world_axis)

    # Map the indices of facing_ratios to their respective local canonical axes
    local_axes = [Vector3(1, 0, 0), Vector3(0, 1, 0), Vector3(0, 0, 1)]
    best_axis = Vector3(0, 0, 0)
    max_dot = -1

    for i, local_axis in enumerate(local_axes):
        # 1. Safe local-to-local check. Skip the axis we want to ignore.
        if abs(local_axis @ ignore_axis) > 0.9:
            continue

        # 2. Grab the scalar dot product for this specific axis
        ratio = facing_ratios[i]
        abs_ratio = abs(ratio)

        # 3. Find the most aligned axis
        if abs_ratio > max_dot:
            max_dot = abs_ratio

            # This comparison now works perfectly because ratio is a float
            direction = 1.0 if ratio >= 0 else -1.0
            best_axis = local_axis * direction

    # up_axis_ratios = []
    # for axis, ratio in zip(ignore_axis, facing_ratios):
    #     if axis:
    #         up_axis_ratios.append(0)
    #     else:
    #         up_axis_ratios.append(ratio)

    # abs_ratios = [abs(_) for _ in up_axis_ratios]
    #
    # most_facing_value = max(abs_ratios)
    #
    # up_axis = []
    # for ratio in up_axis_ratios:
    #     if abs(ratio) == most_facing_value:
    #         up_axis.append(ratio / abs(ratio))
    #     else:
    #         up_axis.append(0)
    # return Vector3(*up_axis)
    return best_axis
