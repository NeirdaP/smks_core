from pymel.core import PyNode
from pymel.core.nodetypes import Joint


def _nodes_are_joints(nodes: list[PyNode]):
    return all([isinstance(_, Joint) for _ in nodes])
