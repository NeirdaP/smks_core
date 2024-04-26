from smks_core.maya.shapes import MayaShapes
from smks_core.maya.xforms import MayaXforms


class RigElements:
    """
    Enum class of Rig Element labels such as controller, guide, frame or pole
    vector
    """
    NURBS_CURVE = 'nurbsCurve'
    CONTROLLER = 'controller'
    SYS_CONTROLLER = 'sys_controller'
    GUIDE_LOCK = 'guide_lock'
    PRESET_CURVE = 'preset_curve'
    FRAME = 'frame'
    LOCATOR = 'locator'
    POLE_VECTOR = 'pole_vector'
    GUIDE = 'guide'
    TRANSFORM = 'transform'
    GROUP = 'group'
    NULL = 'null'
    JOINT = 'joint'
    BASE_JOINT = 'base_joint'
    FK_JOINT = 'fk_joint'
    IK_JOINT = 'ik_joint'
    SKIN_JOINT = 'skin_joint'


    _MAYA_TRANSFORMS_TYPES = {TRANSFORM: MayaXforms.TRANSFORM,
                              GROUP: MayaXforms.TRANSFORM,
                              NULL: MayaXforms.TRANSFORM,
                              JOINT: MayaXforms.JOINT,
                              BASE_JOINT: MayaXforms.JOINT,
                              SKIN_JOINT: MayaXforms.JOINT,
                              FK_JOINT: MayaXforms.JOINT,
                              IK_JOINT: MayaXforms.JOINT}


    _MAYA_SHAPE_TYPES = {NURBS_CURVE: MayaShapes.NURBS_CURVE,
                         CONTROLLER: MayaShapes.NURBS_CURVE,
                         SYS_CONTROLLER: MayaShapes.NURBS_CURVE,
                         PRESET_CURVE: MayaShapes.NURBS_CURVE,
                         FRAME: MayaShapes.NURBS_CURVE,
                         GUIDE_LOCK : MayaShapes.NURBS_CURVE,
                         LOCATOR: MayaShapes.LOCATOR,
                         POLE_VECTOR: MayaShapes.LOCATOR,
                         GUIDE: MayaShapes.NURBS_SURFACE}


    @classmethod
    def transform_type(cls, rig_element_type):
        """
        :param rig_element_type: rig element type name
        :type rig_element_type: str
        :return: transform type associated with given rig element
        :rtype: str
        """
        return cls._MAYA_TRANSFORMS_TYPES.get(rig_element_type)


    @classmethod
    def shape_type(cls, rig_element_type):
        """
        :param rig_element_type: rig element type name
        :type rig_element_type: str
        :return: shape type associated with given rig element
        :rtype: str
        """
        return cls._MAYA_SHAPE_TYPES.get(rig_element_type)


    @classmethod
    def transform_shape(cls, rig_element_type):
        return (cls.transform_type(rig_element_type),
                cls.shape_type(rig_element_type))
