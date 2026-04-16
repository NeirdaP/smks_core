from __future__ import annotations

from dataclasses import dataclass, field

from pymel.core.nodetypes import Transform, Joint, Shape, MakeNurbSphere


@dataclass
class BuiltPymelDagNode:
    """Result of create_guide, usable in both live and dry mode."""
    transform: Transform | Joint | str  # PyMEL node or string name
    shapes: list[Shape] | list[str] = field(default_factory=list)
    make_nurbs_nodes: list[MakeNurbSphere] | list[str] = field(
            default_factory=list)  # makeNurbsCircle/Sphere nodes

    @property
    def transform_name(self) -> str:
        return str(self.transform)

    @property
    def shape_names(self) -> list[str]:
        return [str(shape) for shape in self.shapes]

    @property
    def make_nurbs_nodes_names(self) -> list[str]:
        return [str(node) for node in self.make_nurbs_nodes]

    @property
    def all_names_but_transform(self) -> list[str]:
        """Flat list of shape and make_nurbs_node names."""
        return self.shape_names + self.make_nurbs_nodes_names

    @property
    def all_names(self) -> list[str]:
        """Flat list of all node names (useful for dry-mode validation)."""
        return [self.transform_name] + self.all_names_but_transform
