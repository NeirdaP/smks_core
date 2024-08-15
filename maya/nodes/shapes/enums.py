from smks_core.python.classes import get_class_public_attrs_value


class MayaShape:
    NURBS_CURVE = 'nurbsCurve'
    NURBS_SURFACE = 'nurbsSurface'
    MESH = 'mesh'
    LATTICE = 'lattice'
    LOCATOR = 'locator'
    CAMERA = 'camera'

    @staticmethod
    def get_all_types():
        return get_class_public_attrs_value(MayaShape)
