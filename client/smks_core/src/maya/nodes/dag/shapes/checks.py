from smks_core.src.maya.nodes.attributes.checks import is_connectable_attribute
from smks_core.src.maya.nodes.attributes.get.pymel import get_in_mesh_attr
from smks_core.src.maya.nodes.dag.shapes.get.pymel import get_shape


def check_connectable_meshs(source_msh, dest_msh):
    """
    Return True if dest_msh has no incoming connection in his shape's inMesh
    attribute and False otherwise
    Raise an Error if dest_msh has more than one shape
    """
    source_shape = get_shape(source_msh)
    return is_connectable_attribute(get_in_mesh_attr(source_shape))
