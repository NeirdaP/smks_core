from typing import Dict


def get_optional_remaped_influence(remap_dict: Dict[str, str], influence: str):
    if not remap_dict:
        return None
    return remap_dict.get(influence)
