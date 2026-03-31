from dataclasses import dataclass, field

@dataclass
class BuiltDagNode:
    """Result of create_guide, usable in both live and dry mode."""
    transform: str          # PyMEL node or predicted name
    shapes: list[str] = field(default_factory=list)        # shape names
    make_nurbs_nodes: list[str] = field(default_factory=list)  # makeNurbsCircle/Sphere nodes
    dry: bool = False

    @property
    def all_names(self) -> list[str]:
        """Flat list of all node names (useful for dry-mode validation)."""
        return [str(self.transform)] + self.shapes + self.make_nurbs_nodes
