from pymel import core as pm

from smks_core.maya.nodes.xforms.constants import DEFAULT_SCALE


def create_surface_shape(shape, shape_preset, scale=DEFAULT_SCALE):
    nodes_dict = {'sphere': 'makeNurbSphere'}
    shape_preset_low = shape_preset.lower()
    if shape_preset_low not in nodes_dict:
        raise NameError(f"Preset '{shape_preset}' has no definition in "
                        f"nodes_dict ({nodes_dict}).")
    node_name = nodes_dict.get(shape_preset_low)

    make_node = pm.createNode(node_name, name='_'.join([shape.nodeName(),
                                                        node_name]))
    if hasattr(make_node, 'radius'):
        make_node.radius = max(scale)
    pm.connectAttr(make_node.outputSurface, shape.create)
    return make_node
