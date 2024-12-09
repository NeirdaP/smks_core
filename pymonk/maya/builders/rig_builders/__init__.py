from .arm_ik_parent_switch_post_rig_builder import (
    ArmIkParentSwitchPostRigBuilder as _ArmIkParentSwitchPostRigBuilder)
from .arm_ik_spline_rig_builder import (ArmIkSplineRigBuilder
                                        as _ArmIkSplineRigBuilder)
from .chest_rig_builder import ChestRigBuilder as _ChestRigBuilder
from .ear_fk_rig_builder import EarFkRigBuilder as _EarFkRigBuilder
from .eye_core_rig_builder import EyeCoreRigBuilder as _EyeCoreRigBuilder
from .eye_cornea_rig_builder import EyeCorneaRigBuilder as _EyeCorneaRigBuilder
from .eye_eyeball_rig_builder import (EyeEyeballRigBuilder as
                                      _EyeEyeballRigBuilder)
from .eye_iris_rig_builder import EyeIrisRigBuilder as _EyeIrisRigBuilder
from .eye_pupil_rig_builder import EyePupilRigBuilder as _EyePupilRigBuilder
from .eye_rig_builder import EyeRigBuilder as _EyeRigBuilder
from .eye_specular_rig_builder import (EyeSpecularRigBuilder as
                                       _EyeSpecularRigBuilder)
from .eyes_post_rig_builder import EyesPostRigBuilder as _EyesPostRigBuilder
from .finger_ik_rig_builder import FingerIkRigBuilder as _FingerIkRigBuilder
from .finger_fk_rig_builder import FingerFkRigBuilder as _FingerFkRigBuilder
from .fk_chain_rig_builder import FkChainRigBuilder as _FkChainRigBuilder
from .fk_orient_switch_rig_builder import (FkOrientSwitchRigBuilder
                                           as _FkOrientSwitchRigBuilder)
from .fk_parent_switch_rig_builder import (FkParentSwitchRigBuilder
                                           as _FkParentSwitchRigBuilder)
from .fk_rig_builder import FkRigBuilder as _FkRigBuilder
from .fk_stretch_rig_builder import FkStretchRigBuilder as _FkStretchRigBuilder
from .foot_ik_parent_space_switch_rig_builder import (
    FootIkParentSpaceSwitchRigBuilder as _FootIkParentSpaceSwitchRigBuilder)
from .foot_ik_rig_builder import FootIkRigBuilder as _FootIkRigBuilder
from .geometries_visibility_switch_rig_builder import (
    GeometriesVisibilitySwitchRigBuilder
    as _GeometriesVisibilitySwitchRigBuilder)
from .hand_fingers_rig_builder import (HandFingersRigBuilder
                                       as _HandFingersRigBuilder)
from .hand_ik_parent_switch_rig_builder import (
    HandIkParentSwitchRigBuilder as _HandIkParentSwitchRigBuilder)
from .hand_ik_rig_builder import HandIkRigBuilder as _HandIkRigBuilder
from .head_skin_rig_builder import HeadSkinRigBuilder as _HeadSkinRigBuilder
from .herge_eye_rig_builder import HergeEyeRigBuilder as _HergeEyeRigBuilder
from .foot_hip_aim_ik_post_rig_builder import (FootHipAimIkPostRigBuilder
                                          as _FootHipAimIkPostRigBuilder)
from .hand_clavicle_aim_ik_post_rig_builder import (
    HandClavicleAimIkPostRigBuilder as _HandClavicleAimIkPostRigBuilder)
from .ik_parent_switch_rig_builder import (IkParentSwitchRigBuilder
                                           as _IkParentSwitchRigBuilder)
from .ik_rig_builder import IkRigBuilder as _IkRigBuilder
from .spine_fk_rig_builder import SpineFkRigBuilder as _SpineFkRigBuilder
from .spine_ik_spline_rig_builder import (SpineIkSplineRigBuilder
                                    as _SpineIkSplineRigBuilder)
from .leg_ik_parent_switch_post_rig_builder import (
    LegIkParentSwitchPostRigBuilder as _LegIkParentSwitchPostRigBuilder)
from .leg_ik_rig_builder import LegIkRigBuilder as _LegIkRigBuilder
from .leg_ik_spline_rig_builder import (LegIkSplineRigBuilder
                                        as _LegIkSplineRigBuilder)
from .metacarpal_fk_rig_builder import (MetacarpalFkRigBuilder
                                        as _MetacarpalFkRigBuilder)
from .post_rig_builder import PostRigBuilder as _PostRigBuilder
from .pre_rig_builder import PreRigBuilder as _PreRigBuilder
from .ribbon_rig_builder import RibbonRigBuilder as _RibbonRigBuilder
from .rig_builder import RigBuilder as _RigBuilder
from .root_rig_builder import RootRigBuilder as _RootRigBuilder
from .single_ik_rig_builder import SingleIkRigBuilder as _SingleIkRigBuilder
from .skin_proxy_builder import SkinProxyBuilder as _SkinProxyBuilder
from .skin_rig_builder import SkinRigBuilder as _SkinRigBuilder
from .sole_rig_builder import SoleRigBuilder as _SoleRigBuilder
from .space_switch_rig_builder import (SpaceSwitchRigBuilder
                                       as _SpaceSwitchRigBuilder)
from .spine_skin_rig_builder import SpineSkinRigBuilder as _SpineSkinRigBuilder
from .teeth_rig_builder import TeethRigBuilder as _TeethRigBuilder
from .toes_rig_builder import ToesRigBuilder as _ToesRigBuilder


RIG_BUILDERS = (_PreRigBuilder,
                _EyeRigBuilder,
                _EyeCoreRigBuilder,
                _FingerIkRigBuilder,
                _FkOrientSwitchRigBuilder,
                _FkParentSwitchRigBuilder,
                _FkRigBuilder,
                _SpineFkRigBuilder,
                _SpineSkinRigBuilder,
                _EarFkRigBuilder,
                _FkStretchRigBuilder,
                _ChestRigBuilder,
                _FkChainRigBuilder,
                _FootIkParentSpaceSwitchRigBuilder,
                _FootIkRigBuilder,
                _HandIkParentSwitchRigBuilder,
                _HandIkRigBuilder,
                _HandFingersRigBuilder,
                _MetacarpalFkRigBuilder,
                _FingerFkRigBuilder,
                _HergeEyeRigBuilder,
                _IkParentSwitchRigBuilder,
                _IkRigBuilder,
                _SingleIkRigBuilder,
                _SpineIkSplineRigBuilder,
                _ArmIkSplineRigBuilder,
                _LegIkSplineRigBuilder,
                _LegIkRigBuilder,
                _RibbonRigBuilder,
                _RigBuilder,
                _RootRigBuilder,
                _SkinProxyBuilder,
                _SkinRigBuilder,
                _HeadSkinRigBuilder,
                _SoleRigBuilder,
                _SpaceSwitchRigBuilder,
                _TeethRigBuilder,
                _ToesRigBuilder,
                _GeometriesVisibilitySwitchRigBuilder,
                _PostRigBuilder,
                _ArmIkParentSwitchPostRigBuilder,
                _LegIkParentSwitchPostRigBuilder,
                _HandClavicleAimIkPostRigBuilder,
                _FootHipAimIkPostRigBuilder,
                _EyesPostRigBuilder,
                _EyeCorneaRigBuilder,
                _EyeEyeballRigBuilder,
                _EyeIrisRigBuilder,
                _EyePupilRigBuilder,
                _EyeSpecularRigBuilder,
                )
