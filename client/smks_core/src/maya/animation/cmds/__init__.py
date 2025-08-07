from maya import cmds as mc

from smks_core.src.maya.decorators import undoable


@undoable
def offset_time_range(offset_value):
    for param in ('minTime', 'maxTime', 'animationStartTime',
                  'animationEndTime'):
        value = mc.playbackOptions(**{'query': True, param: True})
        mc.playbackOptions(**{param: value + offset_value})
