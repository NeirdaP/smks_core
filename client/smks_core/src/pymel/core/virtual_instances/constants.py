# Pymel
from pymel.core import Attribute
from pymel.core.nodetypes import (Transform, Joint, ObjectSet, Mesh,
                                  NurbsCurve, NurbsSurface, Reference, Lattice,
                                  FosterParent, BlendShape, Camera, Locator,
                                  Lambert, Blinn, Phong, NonLinear)

STR_TO_PYMEL_TYPE_DICT = {'transform': Transform,
                          'joint': Joint,
                          'objectSet': ObjectSet,
                          'mesh': Mesh,
                          'nurbsCurve': NurbsCurve,
                          'nurbsSurface': NurbsSurface,
                          'reference': Reference,
                          'lattice': Lattice,
                          'fosterParent': FosterParent,
                          'blendShape': BlendShape,
                          # 'DPK_bcs': pm.nt.DPK_bcs,
                          'camera': Camera,
                          'locator': Locator,
                          'lambert': Lambert,
                          'blinn': Blinn,
                          'phong': Phong,
                          'attribute': Attribute,
                          'nonLinear': NonLinear,
}
