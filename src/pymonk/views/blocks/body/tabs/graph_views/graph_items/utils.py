from smks_core.src.pymonk.core.maya.limb_attributes import LimbAttribute
from smks_core.src.pymonk.core.maya.maya_limbs.maya_limb import MayaLimb
from smks_core.src.pymonk.views.blocks.body.tabs.graph_views.graph_items.anim_graph_nodes import (FkAnim, IkAnim, BendAnim, MicroAnim,
                                                                                                  BendExtremeAnim)
from smks_core.src.pymonk.views.blocks.body.tabs.graph_views.graph_items.badge_graph_nodes import (FkBadge, IkBadge, BendBadge,
                                                                                                   BendExtremeBadge, MicroBadge,
                                                                                                   RibbonBadge, IkSplineBadge)
from smks_core.src.pymonk.views.blocks.body.tabs.graph_views.graph_items.guide_graph_nodes import (BaseGuideGraphNode,
                                                                                                   SplitGuideGraphNode,
                                                                                                   TipGuideGraphNode, UpGuideGraphNode)


def get_badge_type_from_sub_type(sub_type: LimbAttribute):
    return {
        LimbAttribute.FK: FkBadge,
        LimbAttribute.IK: IkBadge,
        LimbAttribute.BEND: BendBadge,
        LimbAttribute.BEND_EXTREME: BendExtremeBadge,
        LimbAttribute.MICRO: MicroBadge,
        LimbAttribute.RIBBON: RibbonBadge,
        LimbAttribute.IK_SPLINE: IkSplineBadge
    }[sub_type]


def get_pycoeur_badge_from_sub_type(sub_type: LimbAttribute):
    return {
        LimbAttribute.FK: FkAnim,
        LimbAttribute.IK: IkAnim,
        LimbAttribute.BEND_EXTREME: BendExtremeAnim,
        LimbAttribute.BEND: BendAnim,
        LimbAttribute.MICRO: MicroAnim
    }[sub_type]


def get_graph_nodes_from_guides(limb: MayaLimb):
    base_guide = limb.base_guide
    split_guides_list = limb.split_guides
    tip_guide = limb.tip_guide
    up_guide = limb.up_guide

    guide_joints_list = limb.guide_joints
    graph_nodes = [(base_guide, BaseGuideGraphNode), ]
    for guide in split_guides_list:
        graph_nodes.append((guide, SplitGuideGraphNode))
    if tip_guide:
        graph_nodes.append((tip_guide, TipGuideGraphNode))
    if up_guide:
        graph_nodes.append((up_guide, UpGuideGraphNode))

    return graph_nodes
