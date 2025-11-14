ANIM_CURVE_TYPES = tuple([f'animCurveT{_}' for _ in 'LUAT'])

IN_TAN_TYPES = ['linear', 'spline', 'clamped', 'flat', 'plateau', 'auto']

OUT_TAN_TYPES = list(IN_TAN_TYPES)
OUT_TAN_TYPES.append('step')