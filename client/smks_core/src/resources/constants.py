from smks_core.src.maya.core.nodes.dag.shapes.enums import MayaShapeType
from smks_core.src.maya.core.nodes.dg import MayaDgType
from smks_core.src.maya.core.nodes.rigging_enums import RigDagType
from smks_core.src.maya.core.nodes.dag.transforms.enums import MayaXform
from smks_core.src.maya.rigging.enums import RigModeName


RASTER_EXTS = ('png', 'bmp', 'tif', 'tiff', 'gif', 'jpg', 'jpeg')
VECTOR_EXTS = ('svg', 'eps', 'pdf', 'ai', 'dxf')
EXTS = VECTOR_EXTS + RASTER_EXTS


# name match dict for maya icons with nice names
MAYA_ICONS = {MayaXform.JOINT.value: 'out_joint',
              MayaXform.TRANSFORM.value: 'out_transform',
              MayaXform.POINT_CONSTRAINT.value: 'out_pointConstraint',
              MayaXform.ORIENT_CONSTRAINT.value: 'orientConstraint',
              MayaXform.PARENT_CONSTRAINT.value: 'parentConstraint',
              MayaShapeType.NURBS_CURVE.value: 'out_nurbsCurve',
              MayaShapeType.NURBS_SURFACE.value: 'out_nurbsSurface',
              MayaShapeType.MESH.value: 'pickGeometryObj',
              MayaShapeType.LATTICE.value: 'out_lattice',
              MayaShapeType.LOCATOR.value: 'out_locator',
              MayaShapeType.CAMERA.value: 'out_camera',
              MayaDgType.OBJECT_SET.value: 'out_objectSet',
              RigModeName.CONNECTION.value: 'input',
              RigModeName.HIERARCHY.value: 'parent',
              RigModeName.POINT_AND_ORIENT.value: 'rotate_M',
              RigDagType.RIVET.value: 'out_locator',
              'loops': 'out_dragField',
              'bind_pose': 'goToBindPose',
              'connect_mixamo': 'detachSkin',
              'parent': 'parent',
              'none': 'Mute_ON',
              'ik_spline': 'out_ikSplineSolver'}
# print({k: type(k) for k in MAYA_ICONS.keys()})

