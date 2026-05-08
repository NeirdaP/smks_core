from collections import namedtuple

from smks_core.src.maya.core.nodes.dag.shapes.enums import MayaShapeType
from smks_core.src.maya.core.nodes.dag.transforms.enums import MayaXform
from smks_core.src.maya.core.nodes.rigging_enums import RigDagType


DEFAULT_NODES = ['time1', 'sequenceManager1', 'hardwareRenderingGlobals',
                 'renderPartition', 'renderGlobalsList1', 'defaultLightList1',
                 'defaultShaderList1', 'postProcessList1',
                 'defaultRenderUtilityList1', 'defaultRenderingList1',
                 'lightList1', 'defaultTextureList1', 'lambert1',
                 'standardSurface1', 'particleCloud1', 'initialShadingGroup',
                 'initialParticleSE', 'initialMaterialInfo', 'shaderGlow1',
                 'dof1', 'defaultRenderGlobals', 'defaultRenderQuality',
                 'defaultResolution', 'defaultLightSet', 'defaultObjectSet',
                 'defaultViewColorManager', 'defaultColorMgtGlobals',
                 'hardwareRenderGlobals', 'characterPartition',
                 'defaultHardwareRenderGlobals', 'hyperGraphInfo',
                 'hyperGraphLayout', 'globalCacheControl', 'strokeGlobals',
                 'ikSystem', 'dynController1', 'persp', 'perspShape', 'top',
                 'topShape', 'front', 'frontShape', 'side', 'sideShape',
                 'lightLinker1', 'layerManager', 'defaultLayer',
                 'renderLayerManager', 'defaultRenderLayer']


RigElementStructure = namedtuple('RigElementStructure',
                                 ['xform_type', 'shape_type'])
_MESH = RigElementStructure(MayaXform.TRANSFORM, MayaShapeType.MESH)
_NURBS_CURVE = RigElementStructure(MayaXform.TRANSFORM,
                                   MayaShapeType.NURBS_CURVE)
_TRANSFORM = RigElementStructure(MayaXform.TRANSFORM, None)
_JOINT = RigElementStructure(MayaXform.JOINT, None)
_LOCATOR = RigElementStructure(MayaXform.TRANSFORM, MayaShapeType.LOCATOR)
_NURBS_SURFACE = RigElementStructure(MayaXform.TRANSFORM,
                                     MayaShapeType.NURBS_SURFACE)
_SURF_GUIDE = RigElementStructure(MayaXform.JOINT, MayaShapeType.NURBS_SURFACE)
_CURVE_GUIDE = RigElementStructure(MayaXform.JOINT, MayaShapeType.NURBS_CURVE)

_FOLLICLE = RigElementStructure(MayaXform.TRANSFORM, MayaShapeType.FOLLICLE)


# Define Rigging concepts and their associated default structure (xform, shape)
RIG_DAG_TYPE_TO_STRUCTURE = {
    RigDagType.TRANSFORM      : _TRANSFORM,
    RigDagType.GROUP          : _TRANSFORM,
    RigDagType.NULL           : _TRANSFORM,
    # endregion
    # region Nurbs Curves
    RigDagType.NURBS_CURVE    : _NURBS_CURVE,
    RigDagType.ANIM_CONTROLLER: _NURBS_CURVE,
    RigDagType.SYS_CONTROLLER : _NURBS_CURVE,
    RigDagType.GUIDE_LOCK     : _NURBS_CURVE,
    RigDagType.PRESET_CURVE   : _NURBS_CURVE,
    RigDagType.FRAME          : _NURBS_CURVE,
    # endregion
    # region Joints
    RigDagType.JOINT          : _JOINT,
    RigDagType.BASE_JOINT     : _JOINT,
    RigDagType.FK_JOINT       : _JOINT,
    RigDagType.IK_JOINT       : _JOINT,
    RigDagType.SKIN_JOINT: _JOINT,
    # endregion
    # region Locators
    RigDagType.LOCATOR: _LOCATOR,
    RigDagType.POLE_VECTOR: _LOCATOR,
    RigDagType.RIVET: _LOCATOR,
    # endregion
    # region Nurbs Surfaces
    RigDagType.NURBS_SURFACE: _NURBS_SURFACE,
    RigDagType.GUIDE: _SURF_GUIDE,
    RigDagType.EYE_GUIDE: _CURVE_GUIDE,
    # endregion
    # region Meshes
    RigDagType.MESH: _MESH,
    RigDagType.INPUT_BS: _MESH,
    RigDagType.OUTPUT_BS: _MESH,
    RigDagType.SKIN_PROXY: _MESH,
    RigDagType.SYSTEM_MSH: _MESH,
    # endregion
    # region Pymonk
    RigDagType.LIMB: _JOINT,
    # endregion

    # unused?
    RigDagType.LOC_UP: _LOCATOR,

    RigDagType.FOLLICLE: _FOLLICLE,
}


SCALE_FACTOR_DEFAULT_ATTR = 'scale'