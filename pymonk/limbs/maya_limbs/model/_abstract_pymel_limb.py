from smks_core.maya.pymel.custom import CustomPymelJoint


class _AbstractPymelLimb(CustomPymelJoint):
    """
    Pymel Virtual Instance that stores every important data necessary during
    the guiding and building process of any limbs.
    Also stores the Graph 2d direction and position of the Limb for picker
    representation.
    """
    # PymelLimb specific
    _jointClassID = 'abstract_pymel_limb'
