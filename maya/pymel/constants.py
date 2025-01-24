import pymel.core as pm


STR_TO_PYMEL_TYPE_DICT = {'transform': pm.nt.Transform,
                          'joint': pm.nt.Joint,
                          'objectSet': pm.nt.ObjectSet,
                          'mesh': pm.nt.Mesh,
                          'nurbsCurve': pm.nt.NurbsCurve,
                          'nurbsSurface': pm.nt.NurbsSurface,
                          'reference': pm.nt.Reference,
                          'lattice': pm.nt.Lattice,
                          'fosterParent': pm.nt.FosterParent,
                          'blendShape': pm.nt.BlendShape,
                          # 'DPK_bcs': pm.nt.DPK_bcs,
                          'camera': pm.nt.Camera,
                          'locator': pm.nt.Locator,
                          'lambert': pm.nt.Lambert,
                          'blinn': pm.nt.Blinn,
                          'phong': pm.nt.Phong,
                          # 'lambert': pm.nt.Lambert,
                          'attribute': pm.Attribute,
                          'nonLinear': pm.nt.NonLinear,
}
