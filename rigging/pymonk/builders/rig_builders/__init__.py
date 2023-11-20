from .chest_rig_builder import ChestRigBuilder
from .eye_rig_builder import EyeRigBuilder
from .finger_ik_rig_builder import FingerIkRigBuilder
from .fk_chain_rig_builder import FkChainRigBuilder
from .fk_orient_switch_rig_builder import FkOrientSwitchRigBuilder
from .fk_parent_switch_rig_builder import FkParentSwitchRigBuilder
from .fk_rig_builder import FkRigBuilder
from .foot_ik_parent_space_switch_rig_builder import (
    FootIkParentSpaceSwitchRigBuilder)
from .foot_ik_rig_builder import FootIkRigBuilder
from .hand_ik_parent_switch_rig_builder import HandIkParentSwitchRigBuilder
from .hand_ik_rig_builder import HandIkRigBuilder
from .herge_eye_rig_builder import HergeEyeRigBuilder
from .ik_parent_switch_rig_builder import IkParentSwitchRigBuilder
from .ik_rig_builder import IkRigBuilder
from .ik_spline_rig_builder import IkSplineRigBuilder
from .leg_ik_rig_builder import LegIkRigBuilder
from .post_rig_builder import PostRigBuilder
from .pre_rig_builder import PreRigBuilder
from .ribbon_rig_builder import RibbonRigBuilder
from .rig_builder import RigBuilder
from .root_rig_builder import RootRigBuilder
from .skin_proxy_builder import SkinProxyBuilder
from .skin_rig_builder import SkinRigBuilder
from .sole_rig_builder import SoleRigBuilder
from .space_switch_rig_builder import SpaceSwitchRigBuilder
from .teeth_rig_builder import TeethRigBuilder
from .toes_rig_builder import ToesRigBuilder


RIG_BUILDERS = (
    EyeRigBuilder,
    FingerIkRigBuilder,
    FkOrientSwitchRigBuilder,
    FkParentSwitchRigBuilder,
    FkRigBuilder,
    ChestRigBuilder,
    FkChainRigBuilder,
    FootIkParentSpaceSwitchRigBuilder,
    FootIkRigBuilder,
    HandIkParentSwitchRigBuilder,
    HandIkRigBuilder,
    HergeEyeRigBuilder,
    IkParentSwitchRigBuilder,
    IkRigBuilder,
    IkSplineRigBuilder,
    LegIkRigBuilder,
    PostRigBuilder,
    PreRigBuilder,
    RibbonRigBuilder,
    RigBuilder,
    RootRigBuilder,
    SkinProxyBuilder,
    SkinRigBuilder,
    SoleRigBuilder,
    SpaceSwitchRigBuilder,
    TeethRigBuilder,
    ToesRigBuilder,
)