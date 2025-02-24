from smks_core.src.maya.nodes.enums import MayaNode


class MayaShapeType(MayaNode):
    NURBS_CURVE = 'nurbsCurve'
    NURBS_SURFACE = 'nurbsSurface'
    MESH = 'mesh'
    LATTICE = 'lattice'
    LOCATOR = 'locator'
    CAMERA = 'camera'
    FOLLICLE = 'follicle'
    DEFORM_SQUASH = 'deformSquash'
    DEFORM_BEND = 'deformBend'
