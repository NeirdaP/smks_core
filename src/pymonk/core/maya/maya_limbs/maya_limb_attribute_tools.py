from typing import Dict, Any

from smks_core.src.colors.enums import PrefColor
from smks_core.src.logging import LOGGER
from smks_core.src.pymonk.core.maya.maya_limbs.maya_limb import MayaLimb
from smks_core.src.pymonk.core.maya.limb_hierarchy_tools import get_parent_limb
from smks_core.src.python.dicts import print_dict


def limb_is_followed(limb) -> bool:
    parent = get_parent_limb(limb)
    if parent:
        return is_followed_by(limb, parent)
    return False


def get_edge_color(limb: MayaLimb):
    if limb_is_followed(limb):
        return PrefColor.SOFT_YELLOW.value
    return PrefColor.MAYA_BASE.value


def is_followed_by(limb: MayaLimb, parent: MayaLimb) -> bool:
    """
    Args:
        limb: Limb instance
        parent: Limb instance

    Returns:
        True if limb follows self, or False.
    """
    return f'{parent.model}' in limb.follower_names


def get_limb_node_settings(limb: MayaLimb) -> Dict[str, Any]:
    """
    DEPRECATED? (Unused) TODO - REMOVE
    Return a dict to be passed to GraphNode creation
    """
    return {'label': limb.unique_label.capitalize(),
            'color': limb.color,
            'edge_color': get_edge_color(limb),
            'direction': limb.graph_direction,
            'secondary_direction': limb.secondary_graph_direction,
            'graph_offset': limb.graph_offset,
            'segments': limb.segments,
            'sub_parts': limb.sub_parts,
            'guide_sub_parts': limb.guide_sub_parts,
            'units': limb.units,
            'guide_units': limb.guide_units,
    }


def get_common_limb_settings(limbs):
    limbs_dicts = [_.get_user_settings_attributes_dict() for _ in limbs]

    common_settings_dict = {}
    for i, limb_dict in enumerate(limbs_dicts):
        for key, value in limb_dict.items():
            common_settings_dict[key] = set()  # add keys to dict

    for i, limb_dict in enumerate(limbs_dicts):
        for key, value in limb_dict.items():
            common_settings_dict[key].add(value)  # add value

    print_dict(common_settings_dict, 'common_settings_dict')
    return common_settings_dict
