"""Maya Library."""
import pymel.core as pm


DEFAULT_MAYA_SHAPE_SUFFIX = 'Shape'
#  __  __                     _____
# |  \/  | __ _ _   _  __ _  |_   _|   _ _ __   ___  ___
# | |\/| |/ _` | | | |/ _` |   | || | | | '_ \ / _ \/ __|
# | |  | | (_| | |_| | (_| |   | || |_| | |_) |  __/\__ \
# |_|  |_|\__,_|\__, |\__,_|   |_| \__, | .__/ \___||___/
#               |___/              |___/|_|
TRANSFORM_TYPES = ('transform', 'joint')
BLENDSHAPE_TYPES = ('blendShape', 'DPK_bcs')
DEFORMABLE_TYPES = ('nurbsCurve', 'nurbsSurface', 'mesh', 'lattice')
COMPONENT_TYPES = ('', '')

SKIN_SOURCE_TYPES = list(DEFORMABLE_TYPES)
SKIN_SOURCE_TYPES.append('fosterParent')

SHAPE_TYPES = list(DEFORMABLE_TYPES)
SHAPE_TYPES.extend(['locator', 'camera'])

SHADER_TYPES = ('lambert', 'blinn', 'phong')

COMPONENT_NAMES = {
    'mesh': 'vtx[*]',
    'lattice': 'pt[*][*][*]',
    'nurbsCurve': 'cv[*]',
    'nurbsSurface': 'cv[*][*]',
    'bezierCurve': 'cv[*]',
}

#  ____        __  __      _   _____
# |  _ \ _   _|  \/  | ___| | |_   _|   _ _ __   ___  ___
# | |_) | | | | |\/| |/ _ \ |   | || | | | '_ \ / _ \/ __|
# |  __/| |_| | |  | |  __/ |   | || |_| | |_) |  __/\__ \
# |_|    \__, |_|  |_|\___|_|   |_| \__, | .__/ \___||___/
#        |___/                      |___/|_|
PYMEL_TYPE_DICT = {
    'transform': pm.nt.Transform,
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
}


def get_pm_types(types_constant):
    return tuple([PYMEL_TYPE_DICT.get(_) for _ in types_constant])


PM_TRANSFORM_TYPES = get_pm_types(TRANSFORM_TYPES)
PM_BLENDSHAPE_TYPES = get_pm_types(BLENDSHAPE_TYPES)
PM_DEFORMABLE_TYPES = get_pm_types(DEFORMABLE_TYPES)
PM_COMPONENT_TYPES = tuple([
    pm.MeshFace,
    pm.MeshVertex,
    pm.MeshEdge,
    pm.NurbsCurveCV,
    pm.NurbsSurfaceCV,
    pm.LatticePoint,
])
PM_SKIN_SOURCE_TYPES = get_pm_types(SKIN_SOURCE_TYPES)
PM_SHAPE_TYPES = get_pm_types(SHAPE_TYPES)
PM_SHADER_TYPES = get_pm_types(SHADER_TYPES)

DEFORMER_TYPES = ('nonLinear')

ANIM_CURVE_TYPES = tuple(
    ['animCurve{}'.format(c) for c in ('TL', 'TU', 'TA', 'TT')])
# PM_ANIM_CURVE_TYPES = [PYMEL_TYPE_DICT.get(_) for _ in ANIM_CURVE_TYPES]

MULTI_ATTRIBUTE_TYPES = ('short3', 'long3', 'float3', 'double3', 'compound')
ATTR_TYPES = ('double', 'float', 'double3')
MULTI_TO_SIMPLE_TYPES = {
    'short3': 'short',
    'long3': 'long',
    'float3': 'float',
    'double3': 'double',
    'compound': 'double',
}

IN_TAN_TYPES = ['linear', 'spline', 'clamped', 'flat', 'plateau', 'auto']

OUT_TAN_TYPES = list(IN_TAN_TYPES)
OUT_TAN_TYPES.append('step')

# ATTRIBUTES AND AXES
AXES = tuple('xyz')

DISPLAY_TYPES = ('Normal', 'Template', 'Reference')

MIRROR_PLANES = tuple(['xy', 'xz', 'yz'])

CHANNELS = tuple('rgb')

NEG_AXES = ['-' + a for a in AXES]

ALL_AXES = tuple(list(AXES) + list(NEG_AXES))

AXES_VEC = []

NEG_AXES_VEC = []
for i, a in enumerate(AXES):
    str_repr = '{0:03b}'.format(4 >> i)
    axis = tuple([int(x) for x in list(str_repr)])
    neg_axis = tuple([x * -1 for x in axis])
    AXES_VEC.append(axis)
    NEG_AXES_VEC.append(neg_axis)

ALL_AXES_VEC = AXES_VEC + NEG_AXES_VEC

XFORM_ATTRIBUTES = tuple([c + a for c in 'trs' for a in AXES])
XFORM_ATTS_EXTENDED = tuple(list(XFORM_ATTRIBUTES) + list('trs'))
JOINTS_XFORM_ATTS_EXTENDED = tuple(
    list(XFORM_ATTS_EXTENDED) + ['jo{}'.format(_) for _ in AXES] + ['jo'])

# MATRIX IDENTITY
IDENTITY = [
    1.0, 0.0, 0.0, 0.0,
    0.0, 1.0, 0.0, 0.0,
    0.0, 0.0, 1.0, 0.0,
    0.0, 0.0, 0.0, 1.0
]

JOINT_DISPLAY_NONE = 2

DEFAULT_SCALE = (1,) * 3

ROOT_NS = ':'

SHARED_REF_NODE = 'sharedReferenceNode'

MAYA_COLORS = [
    ("grey", (0.50, 0.50, 0.50)),
    ("black", (0.00, 0.00, 0.00)),
    ("dark grey", (0.25, 0.25, 0.25)),
    ("light grey", (0.50, 0.50, 0.50)),
    ("dark red", (0.61, 0.00, 0.16)),
    ("dark blue", (0.00, 0.02, 0.38)),
    ("blue", (0.00, 0.00, 1.00)),
    ("dark green", (0.00, 0.27, 0.10)),
    ("dark purple", (0.15, 0.00, 0.26)),
    ("fuchsia", (0.78, 0.00, 0.78)),
    ("brown", (0.54, 0.28, 0.20)),
    ("dark brown", (0.25, 0.14, 0.12)),
    ("brown red", (0.60, 0.15, 0.00)),
    ("red", (1.00, 0.00, 0.00)),
    ("green", (0.00, 1.00, 0.00)),
    ("fade blue", (0.00, 0.25, 0.60)),
    ("white", (1.00, 1.00, 1.00)),
    ("yellow", (1.00, 1.00, 0.00)),
    ("light blue", (0.39, 0.86, 1.00)),
    ("light green", (0.26, 1.00, 0.64)),
    ("pink", (1.00, 0.69, 0.69)),
    ("orange", (0.89, 0.67, 0.47)),
    ("light yellow", (1.00, 1.00, 0.39)),
    ("fade green", (0.00, 0.60, 0.33)),
    ("light brown", (0.63, 0.42, 0.19)),
    ("kaki", (0.62, 0.63, 0.19)),
    ("grass green", (0.41, 0.63, 0.19)),
    ("blue green", (0.19, 0.63, 0.36)),
    ("turquoise", (0.19, 0.63, 0.63)),
    ("light fade blue", (0.19, 0.40, 0.63)),
    ("purple", (0.43, 0.19, 0.63)),
    ("mauve", (0.63, 0.19, 0.42))
]

ROTATE_ORDERS = [
    'xyz',
    'yzx',
    'zxy',
    'xzy',
    'yxz',
    'zyx',
]
