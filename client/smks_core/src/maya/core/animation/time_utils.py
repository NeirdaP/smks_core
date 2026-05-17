from maya import cmds

from smks_core.src.maya.core.decorators import undoable


@undoable
def offset_time_range(offset_value):
    for param in ('minTime', 'maxTime', 'animationStartTime',
                  'animationEndTime'):
        value = cmds.playbackOptions(**{'query': True, param: True})
        cmds.playbackOptions(**{param: value + offset_value})


def get_current_frame():
    """Get Current Frame.

    :return: Time Slider's Current Frame number
    :rtype: float
    """
    current_frame = cmds.currentTime(q=True)
    return current_frame


def get_current_time_range_min():
    """Get Current Time Range Minimum.

    :return: Time Range's Minimum frame number
    :rtype: float
    """
    min_time = cmds.playbackOptions(q=True, minTime=True)
    return min_time


def get_current_time_range_max():
    """Get Current Time Range Maximum.

    :return: Time Range's Maximum frame number
    :rtype: float
    """
    max_time = cmds.playbackOptions(q=True, maxTime=True)
    return max_time


def get_global_time_range_min():
    """Get Global Time Range Minimum.

    :return: Global Time Range's Minimum frame number
    :rtype: float
    """
    global_min_time = cmds.playbackOptions(q=True, animationStartTime=True)
    return global_min_time


def get_global_time_range_max():
    """Get Global Time Range Maximum.

    :return: Global Time Range's Maximum frame number
    :rtype: float
    """
    global_max_time = cmds.playbackOptions(q=True, animationEndTime=True)
    return global_max_time


def get_playback_slider():
    """Get Playback Slider.

    :return: Global Time Range's Maximum frame number
    :rtype: unicode
    """
    return mel.eval('$temp_variable = $gPlayBackSlider')


def get_selected_time_range(playback_slider=None):
    """Get Selected Time Range.

    :return: Selected time range as such: [float(minimum), float(maximum)]
    :rtype: list
    """
    if not playback_slider:
        playback_slider = get_playback_slider()
    selected_time_range = cmds.timeControl(playback_slider, query=True,
                                         rangeArray=True)
    return selected_time_range
