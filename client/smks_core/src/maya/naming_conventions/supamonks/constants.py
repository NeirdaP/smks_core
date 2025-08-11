from collections import OrderedDict

# from smks_core.src.maya import CoreElement
from smks_core.src.linguistics.naming_conventions.sides import SideName
from smks_core.src.maya.naming_conventions.maya_naming_convention import (
    CoreElement)
from smks_core.src.maya.nodes.dag.shapes.enums import MayaShapeType
# from smks_core.src.maya import (RigDagType,
#                                 RigDgType)
from smks_core.src.maya.nodes.dg.enums import MayaDgType
from smks_core.src.maya.nodes.rigging.enums import RigDagType, RigDgType
from smks_core.src.maya.nodes.xforms.enums import MayaXform


SIDES = OrderedDict([(None, ''),
                     (SideName.CENTER, ''),
                     (SideName.EXPLICIT_CENTER, 'c'),
                     (SideName.LEFT, 'l'),
                     (SideName.RIGHT, 'r')])


TYPES = {
    RigDagType.FRAME.value                 : 'frame',
    MayaDgType.ADD_DOUBLE_LINEAR.value     : 'adl',
    MayaDgType.ARC_LENGTH_DIMENSION.value  : 'ald',
    MayaDgType.BLEND_COLORS.value          : 'bc',
    MayaDgType.BLENDSHAPE.value            : 'bs',
    MayaDgType.BEND.value                  : 'bend',
    MayaShapeType.CAMERA.value             : 'camera',
    MayaDgType.CONDITION.value             : 'cnd',
    MayaDgType.CONTROLLER.value            : 'anim',
    MayaDgType.CURVE_FROM_MESH.value       : 'cfm',
    MayaDgType.CURVE_FROM_SURFACE_ISO.value: 'cfsi',
    MayaDgType.CURVE_INFO.value            : 'ci',
    MayaDgType.DISTANCE_BETWEEN.value      : 'dist',
    MayaShapeType.FOLLICLE.value           : 'folShape',
    MayaXform.IK_HANDLE.value              : 'ik',
    MayaXform.JOINT.value                  : 'skin',
    MayaDgType.LATTICE.value               : 'ffd',
    MayaShapeType.LOCATOR.value         : 'loc',
    MayaDgType.LOFT.value               : 'loft',
    MayaDgType.MAKE_NURB_CIRCLE.value   : 'mnc',
    MayaShapeType.MESH.value            : 'msh',
    MayaDgType.MULT_DOUBLE_LINEAR.value : 'mdl',
    MayaDgType.MULTIPLY_DIVIDE.value    : 'md',
    MayaShapeType.NURBS_CURVE.value     : 'crv',
    MayaShapeType.NURBS_SURFACE.value   : 'surf',
    MayaDgType.PLACED_2D_TEXTURE.value  : 'p2t',
    MayaDgType.PLUS_MINUS_AVERAGE.value : 'pma',
    MayaDgType.POINT_ON_SURFACE_INFO.value: 'posi',
    MayaDgType.POINT_ON_CURVE_INFO.value: 'poci',
    MayaDgType.CLOSEST_POINT_ON_MESH.value: 'cpom',
    MayaDgType.CLOSEST_POINT_ON_SURFACE.value: 'cpos',
    MayaDgType.RAMP.value               : 'ramp',
    MayaDgType.REVERSE_CURVE.value      : 'rcrv',
    MayaDgType.REBUILD_CURVE.value      : 'rc',
    MayaDgType.REMAP_VALUE.value        : 'rv',
    MayaDgType.REVERSE.value            : 'rvs',
    MayaDgType.REVERSE_SURFACE.value    : 'rs',
    MayaDgType.SET.value                : 'set',
    MayaDgType.OBJECT_SET.value         : 'set',
    MayaDgType.SET_RANGE.value          : 'sr',
    MayaDgType.SKIN_CLUSTER.value       : 'sc',
    MayaXform.TRANSFORM.value              : '',
    MayaXform.AIM_CONSTRAINT.value         : 'aimConstraint',
    MayaDgType.COMPOSE_MATRIX.value        : 'cm',
    MayaDgType.DECOMPOSE_MATRIX.value      : 'dm',
    MayaDgType.BLEND_MATRIX.value          : 'bm',
    RigDagType.BASE_JOINT.value            : 'jnt',
    RigDagType.SYS_CONTROLLER.value        : 'ctrl',
    RigDgType.BCS_NODE.value               : 'bcs_node',
    RigDgType.BLEND_SHAPE_NODE.value       : 'bs_node',
    RigDagType.FK_JOINT.value              : 'fk',
    RigDagType.GROUP.value                 : 'grp',
    RigDagType.GUIDE.value                 : 'guide',
    RigDagType.GUIDE_LOCK.value            : 'guide_lock',
    RigDagType.INPUT_BS.value              : 'input_bs',
    RigDagType.IK_JOINT.value              : 'ik',
    RigDagType.LIMB.value                  : 'limb',
    RigDagType.LOC_UP.value                : 'loc_up',
    RigDagType.NULL.value                  : 'null',
    RigDagType.OUTPUT_BS.value             : 'output_bs',
    RigDagType.POLE_VECTOR.value           : 'pv',
    RigDagType.RIVET.value                 : 'rvt',
    RigDagType.SKIN_JOINT.value            : 'skin',
    RigDagType.SYSTEM_MSH.value            : 'geo',
    RigDagType.SKIN_PROXY.value            : 'skin_proxy_geo'}


ATTRIBUTES = {'reset': 'resetAttr',
              'skin': 'skin_dict',
              'multiply': 'mult',
              'roll': 'auto_roll',
              'ik_switch': 'ik',
              'rf_footRoll': 'footRoll',
              'rf_upDown': 'upDown',
              'rf_curl': 'curl',
              'rf_tipToe': 'tipToe',
              'rf_toesFlex': 'toesFlex',
              'rf_toesBend': 'toesBend',
              'rf_toesTwist': 'toesTwist',
              'rf_sides': 'sides',
              'rf_bank': 'bank',
              'rf_leftRight': 'leftRight'}


SPECIAL_CORE_NAMES = OrderedDict([(CoreElement.RIG_ROOT, 'rig_root'),
                                  (CoreElement.ASSET, 'asset'),
                                  (CoreElement.FIRST_CTRL, 'position'),
                                  (CoreElement.SECOND_CTRL, 'traj'),
                                  (CoreElement.THIRD_CTRL, 'fly')])


SETS = {'all_controllers': 'all_anim_set'}
