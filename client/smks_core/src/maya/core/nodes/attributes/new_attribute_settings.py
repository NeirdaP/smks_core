from __future__ import annotations

from dataclasses import dataclass, asdict

from smks_core.src.maya.core.nodes.attributes.enums import AttributeType


@dataclass(frozen=True, repr=False)
class NewAttributeSettings:
    """
    A clean, immutable container for attribute configuration.
    Methods:
        - get_add_attr_kwargs: provides optional arguments dict to use with
        add_attr function.
    """
    ln: str
    min_value: float | None = None
    max_value: float | None = None
    dv: int | float | None = None
    keyable: bool = False
    lock: bool = False
    channel_box: bool = False
    multi: bool = False
    attribute_type: AttributeType=None

    # def get_add_attr_kwargs(self) -> dict:
    #     """Returns only the non-None values for cmds.addAttr."""
    #     # Standard dataclass to dict conversion
    #     full_dict = asdict(self)
    #
    #     exclude = [
    #         'ln', 'attribute_type',
    #         # 'lock', 'channel_box'
    #     ]
    #
    #     # Filter out None and internal names if necessary
    #     return {k: v for k, v in full_dict.items()
    #             if v is not None and k not in exclude}

    def get_add_attr_kwargs(self) -> dict:
        import dataclasses
        exclude = ['ln', 'attribute_type']
        return {f.name: getattr(self, f.name) for f in dataclasses.fields(self)
            if f.name not in exclude and getattr(self, f.name) is not None}

    def __repr__(self) -> str:
        return self.ln
