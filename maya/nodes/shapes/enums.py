from enum import Enum


class MayaShape(Enum):
    NURBS_CURVE = 'nurbsCurve'
    NURBS_SURFACE = 'nurbsSurface'
    MESH = 'mesh'
    LATTICE = 'lattice'
    LOCATOR = 'locator'
    CAMERA = 'camera'
    FOLLICLE = 'follicle'
