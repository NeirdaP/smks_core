from collections import OrderedDict

from smks_core.maya.animation import FRAME
from smks_core.maya.naming_conventions.enums import CoreElement
from smks_core.maya.naming_conventions.sides import SideName
from smks_core.maya.nodes.shapes.enums import MayaShape
from smks_core.maya.nodes.types.enums import (MayaDgType, RigDagType,
                                              RigDgType)
from smks_core.maya.nodes.xforms.enums import MayaXform


SIDES = OrderedDict([(None, ''),
                     (SideName.CENTER, ''),
                     (SideName.EXPLICIT_CENTER, 'c'),
                     (SideName.LEFT, 'l'),
                     (SideName.RIGHT, 'r')])


TYPES = {
    FRAME                            : 'frame',
    MayaDgType.ADD_DOUBLE_LINEAR     : 'adl',
    MayaDgType.ARC_LENGTH_DIMENSION  : 'ald',
    MayaDgType.BLEND_COLORS          : 'bc',
    MayaDgType.BLENDSHAPE            : 'bs',
    MayaDgType.BEND                  : 'bend',
    MayaShape.CAMERA                : 'camera',
    MayaDgType.CONDITION             : 'cnd',
    MayaDgType.CONTROLLER            : 'anim',
    MayaDgType.CURVE_FROM_SURFACE_ISO: 'cfsi',
    MayaDgType.CURVE_INFO            : 'ci',
    MayaDgType.DISTANCE_BETWEEN      : 'dist',
    MayaShape.FOLLICLE              : 'folShape',
    MayaXform.IK_HANDLE             : 'ik',
    MayaXform.JOINT                  : 'skin',
    MayaDgType.LATTICE               : 'ffd',
    MayaShape.LOCATOR               : 'loc',
    MayaDgType.LOFT                  : 'loft',
    MayaDgType.MAKE_NURB_CIRCLE      : 'mnc',
    MayaShape.MESH                  : 'msh',
    MayaDgType.MULT_DOUBLE_LINEAR    : 'mdl',
    MayaDgType.MULTIPLY_DIVIDE       : 'md',
    MayaShape.NURBS_CURVE           : 'crv',
    MayaShape.NURBS_SURFACE         : 'surf',
    MayaDgType.PLACED_2D_TEXTURE     : 'p2t',
    MayaDgType.PLUS_MINUS_AVERAGE    : 'pma',
    MayaDgType.POINT_ON_CURVE_NFO    : 'poci',
    MayaDgType.RAMP                  : 'ramp',
    MayaDgType.REVERSE_CURVE         : 'rcrv',
    MayaDgType.REBUILD_CURVE         : 'rc',
    MayaDgType.REMAP_VALUE           : 'rv',
    MayaDgType.REVERSE               : 'rvs',
    MayaDgType.REVERSE_SURFACE       : 'rs',
    MayaDgType.SET                   : 'set',
    MayaDgType.OBJECT_SET            : 'set',
    MayaDgType.SET_RANGE             : 'sr',
    MayaDgType.SKIN_CLUSTER          : 'sc',
    MayaXform.TRANSFORM               : '',
    MayaDgType.COMPOSE_MATRIX        : 'cm',
    MayaDgType.DECOMPOSE_MATRIX      : 'dm',
    MayaDgType.BLEND_MATRIX          : 'bm',
    RigDagType.BASE_JOINT            : 'jnt',
    RigDagType.SYS_CONTROLLER        : 'ctrl',
    RigDgType.BCS_NODE               : 'bcs_node',
    RigDgType.BLEND_SHAPE_NODE       : 'bs_node',
    RigDagType.FK_JOINT              : 'fk',
    RigDagType.GROUP                 : 'grp',
    RigDagType.GUIDE                 : 'guide',
    RigDagType.GUIDE_LOCK            : 'guide_lock',
    RigDagType.INPUT_BS              : 'input_bs',
    RigDagType.IK_JOINT              : 'ik',
    RigDagType.LIMB                    : 'limb',
    RigDagType.LOC_UP                  : 'loc_up',
    RigDagType.NULL                    : 'null',
    RigDagType.OUTPUT_BS               : 'output_bs',
    RigDagType.POLE_VECTOR             : 'pv',
    RigDagType.RIVET                   : 'rvt',
    RigDagType.SKIN_JOINT              : 'skin',
    RigDagType.SYSTEM_MSH              : 'geo',
    RigDagType.SKIN_PROXY              : 'skin_proxy_geo'}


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
