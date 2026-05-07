from maya import cmds

from smks_core.src.maya.core.decorators import undoable


@undoable
def offset_time_range(offset_value):
    for param in ('minTime', 'maxTime', 'animationStartTime',
                  'animationEndTime'):
        value = cmds.playbackOptions(**{'query': True, param: True})
        cmds.playbackOptions(**{param: value + offset_value})
