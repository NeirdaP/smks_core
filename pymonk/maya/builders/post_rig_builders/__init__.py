from .auto_aim_ik_chain_post_rig_builder import (
    AutoAimIkChainPostRigBuilder as _AutoAimIkChainPostRigBuilder)

from .fk_stretch_post_rig_builder import (FkStretchPostRigBuilder as
                                          _FkStretchPostRigBuilder)

from .arm_ik_parent_switch_post_rig_builder import (
    ArmIkParentSwitchPostRigBuilder as _ArmIkParentSwitchPostRigBuilder)

from .eyes_post_rig_builder import EyesPostRigBuilder as _EyesPostRigBuilder

from .foot_hip_aim_ik_post_rig_builder import (FootHipAimIkPostRigBuilder as
                                               _FootHipAimIkPostRigBuilder)

from .hand_clavicle_aim_ik_post_rig_builder import (
    HandClavicleAimIkPostRigBuilder as _HandClavicleAimIkPostRigBuilder)

from .leg_ik_parent_switch_post_rig_builder import (
    LegIkParentSwitchPostRigBuilder as _LegIkParentSwitchPostRigBuilder)

from .hand_ik_parent_switch_rig_builder import (HandIkParentSwitchPostRigBuilder as
                                                _HandIkParentSwitchRigBuilder)


POST_RIG_BUILDERS = (
    _ArmIkParentSwitchPostRigBuilder,
    _AutoAimIkChainPostRigBuilder,
    _FkStretchPostRigBuilder,
    _EyesPostRigBuilder,
    _FootHipAimIkPostRigBuilder,
    _HandClavicleAimIkPostRigBuilder,
    _LegIkParentSwitchPostRigBuilder,
    _HandIkParentSwitchRigBuilder,
)
