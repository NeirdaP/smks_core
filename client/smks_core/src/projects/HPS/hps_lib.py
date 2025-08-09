

# Motion Builder naming convention
_NAMING_CONVENTION = {
    'sides': ('Left', 'Right'),
    'arm_limbs': ('Arm', 'ForeArm', 'Hand'),
    'leg_limbs': ('UpLeg', 'Leg', 'Foot'),
    'foot_limbs': ('Foot', 'ToeBase', 'Toe_End'),
    'orient_limbs': ('Arm', 'UpLeg', 'Head'),
    'roll_pattern': '*Leaf*',
}

# Rig conventions
_AXES_CONVENTION = {
    'primary_axis': (1, 0, 0),
    'secondary_axis': (0, 0, 1),
    'world_up': (0, 1, 0)
}


def get(data):
    if data in _NAMING_CONVENTION:
        return _NAMING_CONVENTION.get(data)
    elif data in _AXES_CONVENTION:
        return _AXES_CONVENTION.get(data)
