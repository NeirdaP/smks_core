from __future__ import annotations

from dataclasses import dataclass

from pymel.core.nodetypes import ShadingDependNode, ShadingEngine


@dataclass
class BuiltShader:
    """Result of create_guide, usable in both live and dry mode."""
    shading_node: ShadingDependNode | str  # PyMEL node or string name
    shading_engine: ShadingEngine | str = None

    @property
    def shading_node_name(self) -> str:
        return str(self.shading_node)

    @property
    def shading_engine_name(self) -> str:
        return str(self.shading_engine)

    @property
    def all_names(self) -> list[str]:
        """Flat list of all node names (useful for dry-mode validation)."""
        return [self.shading_node_name, self.shading_engine_name]
