from pymel import core as pm
from pymel.core.nodetypes import MakeNurbSphere

from smks_core.src.maya.core.nodes.dag.shapes.nurbs_curves.presets.enums import (
    ShapePreset)
from smks_core.src.maya.core.nodes.dg.enums import MayaDgType
from smks_core.src.maya.core.nodes.xforms.constants import DEFAULT_SCALE


def create_surface_shape(shape, shape_preset: ShapePreset,
                         scale=DEFAULT_SCALE) -> MakeNurbSphere:
    nodes_dict = {ShapePreset.SPHERE: MayaDgType.MAKE_NURB_SPHERE, }
    node_type = nodes_dict[shape_preset].value
    make_node = pm.createNode(node_type,
                              name=f'{shape.nodeName()}_{node_type}')
    if hasattr(make_node, 'radius'):
        make_node.radius = max(scale)
    pm.connectAttr(make_node.outputSurface, shape.create)
    return make_node
