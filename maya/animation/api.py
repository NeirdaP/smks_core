from typing import Optional

from maya.api import OpenMaya, OpenMayaAnim


def set_time_line(start: Optional[None, float, OpenMaya.MTime] = None,
                  end: Optional[None, float, OpenMaya.MTime] = None,
                  animation=True, min_max=True):
    """!@Brief Set start time.
               Lors de l'import fbx le MTime peut etre modifie. On surcharge donc avec MTime.uiUnit
    """

    anim_control = OpenMayaAnim.MAnimControl()

    if start is not None:
        if isinstance(start, (int, float)):
            start = OpenMaya.MTime(start, OpenMaya.MTime.uiUnit())
        if animation:
            anim_control.setAnimationStartTime(start)
        if min_max:
            anim_control.setMinTime(start)

    if end is not None:
        if isinstance(end, (int, float)):
            end = OpenMaya.MTime(end, OpenMaya.MTime.uiUnit())
        if animation:
            anim_control.setAnimationEndTime(end)
        if min_max:
            anim_control.setMaxTime(end)
