from smks_core.src.maya.core.nodes.constraints.enums import ConstraintType

CONSTRAINT_TYPES = (ConstraintType.PARENT,
                    ConstraintType.ORIENT,
                    ConstraintType.POINT,
                    ConstraintType.AIM,
                    ConstraintType.SCALE)


class WorldUpType:
    OBJECT = "object"
