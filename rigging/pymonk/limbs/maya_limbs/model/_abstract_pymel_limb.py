from smks_core.utils.maya import pymel_tools


class _AbstractPymelLimb(pymel_tools.CustomPymelJoint):
    """
    Pymel Virtual Instance that stores every important data necessary during
    the guiding and building process of any limbs.
    Also stores the Graph 2d direction and position of the Limb for picker
    representation.
    """
    # PymelLimb specific
    _jointClassID = 'abstract_pymel_limb'
