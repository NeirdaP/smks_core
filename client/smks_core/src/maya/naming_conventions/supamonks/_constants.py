from collections import OrderedDict

from smks_core.src.smks_utils.linguistics import SideName

from smks_core.src.maya.naming_conventions.maya_naming_convention import (
    CoreElement)
from smks_core.src.maya.core.nodes.dag.shapes.enums import MayaShapeType
from smks_core.src.maya.core.nodes.dg import MayaDgType, RigDgType
from smks_core.src.maya.core.nodes.rigging_enums import RigDagType
from smks_core.src.maya.core.nodes.dag.transforms.enums import MayaXform


SIDES = OrderedDict([(None, ''),
                     (SideName.CENTER, ''),
                     (SideName.EXPLICIT_CENTER, 'c'),
                     (SideName.LEFT, 'l'),
                     (SideName.RIGHT, 'r')])
TYPES = {
    MayaDgType.ADD_DOUBLE_LINEAR.value     : 'adl',
    MayaDgType.ARC_LENGTH_DIMENSION.value  : 'ald',
    MayaDgType.BLEND_COLORS.value          : 'bc',
    MayaDgType.CONDITION.value             : 'cnd',
    MayaDgType.CONTROLLER_TAG.value        : 'tag',
    MayaDgType.CURVE_FROM_MESH.value       : 'cfm',
    MayaDgType.CURVE_FROM_SURFACE_ISO.value: 'cfsi',
    MayaDgType.CURVE_INFO.value            : 'ci',
    MayaDgType.DISTANCE_BETWEEN.value      : 'dist',
    MayaDgType.LOFT.value                  : 'loft',
    MayaDgType.MAKE_NURB_CIRCLE.value      : 'mnc',
    MayaDgType.MULT_DOUBLE_LINEAR.value    : 'mdl',
    MayaDgType.MULTIPLY_DIVIDE.value       : 'md',
    MayaDgType.PLACE_2D_TEXTURE.value      : 'p2t',
    MayaDgType.PLUS_MINUS_AVERAGE.value    : 'pma',
    MayaDgType.POINT_ON_SURFACE_INFO.value: 'posi',
    MayaDgType.POINT_ON_CURVE_INFO.value: 'poci',
    MayaDgType.CLOSEST_POINT_ON_MESH.value: 'cpom',
    MayaDgType.CLOSEST_POINT_ON_SURFACE.value: 'cpos',
    MayaDgType.RAMP.value: 'ramp',
    MayaDgType.REVERSE_CURVE.value: 'rcrv',
    MayaDgType.REBUILD_CURVE.value: 'rc',
    MayaDgType.REMAP_VALUE.value: 'rv',
    MayaDgType.REVERSE.value: 'rvs',
    MayaDgType.REVERSE_SURFACE.value: 'rs',
    MayaDgType.SET.value: 'set',
    MayaDgType.OBJECT_SET.value: 'set',
    MayaDgType.SET_RANGE.value: 'sr',

    MayaDgType.COMPOSE_MATRIX.value: 'cm',
    MayaDgType.DECOMPOSE_MATRIX.value: 'dm',
    MayaDgType.BLEND_MATRIX.value: 'bm',
    MayaDgType.LAMBERT.value: "lambert",

    MayaDgType.BLENDSHAPE.value: 'bsNode',
    MayaDgType.BEND.value: 'bend',
    MayaDgType.WAVE.value: 'wave',
    MayaDgType.SQUASH.value: 'squash',
    MayaDgType.LATTICE.value: 'ffd',
    MayaDgType.FLARE.value: 'flare',
    MayaDgType.SKIN_CLUSTER.value: 'sc',

    # MayaDeformerType.BLENDSHAPE.value: 'bsNode',
    # MayaDeformerType.BEND.value: 'bend',
    # MayaDeformerType.WAVE.value: 'wave',
    # MayaDeformerType.SQUASH.value: 'squash',
    # MayaDeformerType.LATTICE.value: 'ffd',
    # MayaDeformerType.SKIN_CLUSTER.value: 'skinCluster',
    # MayaDeformerType.FLARE.value: 'flare',

    # Maya Xform
    MayaXform.IK_HANDLE.value: 'ik',
    MayaXform.JOINT.value: 'skin',
    MayaXform.TRANSFORM.value: '',
    MayaXform.POINT_CONSTRAINT.value: 'pointConstraint',
    MayaXform.ORIENT_CONSTRAINT.value: 'orientConstraint',
    MayaXform.AIM_CONSTRAINT.value: 'aimConstraint',
    MayaXform.PARENT_CONSTRAINT.value: 'parentConstraint',
    MayaXform.GEOMETRY_CONSTRAINT.value: 'geometryConstraint',
    MayaXform.SCALE_CONSTRAINT.value: 'scaleConstraint',

    # Maya Shape Type
    MayaShapeType.CAMERA.value: 'camera',
    MayaShapeType.FOLLICLE.value: 'folShape',
    MayaShapeType.LOCATOR.value: 'loc',
    MayaShapeType.MESH.value         : 'msh',
    MayaShapeType.NURBS_CURVE.value  : 'crv',
    MayaShapeType.NURBS_SURFACE.value: 'surf',

    # Rig Dg Type
    RigDgType.TARGET.value           : 'bs',
    RigDgType.BCS_NODE.value         : 'bcs_node',
    RigDgType.BLEND_SHAPE_NODE.value : 'bs_node',

    # Rig Dag Type
    RigDagType.ANIM_CONTROLLER.value : "anim",
    RigDagType.BASE_JOINT.value      : 'jnt',
    RigDagType.FRAME.value           : 'frame',
    RigDagType.SYS_CONTROLLER.value  : "ctrl",
    RigDagType.FK_JOINT.value        : 'fk',
    RigDagType.GROUP.value           : 'grp',
    RigDagType.GUIDE.value           : 'guide',
    RigDagType.GUIDE_LOCK.value      : 'guide_lock',
    RigDagType.INPUT_BS.value        : 'input_bs',
    RigDagType.IK_JOINT.value        : 'ik',
    RigDagType.LIMB.value            : 'limb',
    RigDagType.LOC_UP.value: 'loc_up',
    RigDagType.NULL.value: 'null',
    RigDagType.OUTPUT_BS.value: 'output_bs',
    RigDagType.POLE_VECTOR.value: 'pv',
    RigDagType.RIVET.value: 'rvt',
    RigDagType.SKIN_JOINT.value: 'skin',
    RigDagType.SYSTEM_MSH.value: 'geo',
    RigDagType.SKIN_PROXY.value: 'skin_proxy_geo',
}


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


SETS = {'all_controllers': "all_anim_set"}
