from smks_core.pymonk.maya.builders.post_rig_builders.\
    auto_aim_ik_chain_post_rig_builder import (
    AutoAimIkChainPostRigBuilder as _AutoAimIkChainPostRigBuilder)

from smks_core.pymonk.maya.builders.post_rig_builders.\
    fk_stretch_post_rig_builder import (FkStretchPostRigBuilder as
                                             _FkStretchPostRigBuilder)

from smks_core.pymonk.maya.builders.post_rig_builders.\
    arm_ik_parent_switch_post_rig_builder import (
    ArmIkParentSwitchPostRigBuilder as _ArmIkParentSwitchPostRigBuilder)

from smks_core.pymonk.maya.builders.post_rig_builders.eyes_post_rig_builder\
    import EyesPostRigBuilder as _EyesPostRigBuilder

from smks_core.pymonk.maya.builders.post_rig_builders.\
    foot_hip_aim_ik_post_rig_builder import (FootHipAimIkPostRigBuilder as
                                                  _FootHipAimIkPostRigBuilder)

from smks_core.pymonk.maya.builders.post_rig_builders.\
    hand_clavicle_aim_ik_post_rig_builder import (
    HandClavicleAimIkPostRigBuilder as _HandClavicleAimIkPostRigBuilder)

from smks_core.pymonk.maya.builders.post_rig_builders.\
    leg_ik_parent_switch_post_rig_builder import (
    LegIkParentSwitchPostRigBuilder as _LegIkParentSwitchPostRigBuilder)

POST_RIG_BUILDERS = (
    _ArmIkParentSwitchPostRigBuilder,
    _AutoAimIkChainPostRigBuilder,
    _FkStretchPostRigBuilder,
    _EyesPostRigBuilder,
    _FootHipAimIkPostRigBuilder,
    _HandClavicleAimIkPostRigBuilder,
    _LegIkParentSwitchPostRigBuilder,
)
