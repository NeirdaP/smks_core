from __future__ import annotations

from smks_core.src.maya.core.nodes.attributes import NewAttributeSettings


def normalize_attribute(attribute: str | NewAttributeSettings) -> str:
    """
    Helper function that always outputs a Maya-compatible attribute name
    string, extracting the long name (.ln) if a NewAttributeSettings object is
    passed.
    """
    if isinstance(attribute, str):
        return attribute
    elif isinstance(attribute, NewAttributeSettings):
        return attribute.ln
    raise TypeError(f"Expected either str or NewAttributeSettings, got: "
                    f"{attribute} of type: {type(attribute).__name__}.")
