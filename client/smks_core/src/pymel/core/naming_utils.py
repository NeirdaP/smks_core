from pymel.core import PyNode

from smks_core.src.maya.naming_conventions import DEFAULT_NAMING_CONVENTION
from smks_core.src.pymel.core.virtual_instances.utils import get_pymel_item


def get_item_side(item, naming_convention=DEFAULT_NAMING_CONVENTION):
    """Return item side."""
    # if '_' not in str(item):
    #     LOGGER.error("Given item ('{}') has no '_' in its name.".format(item))
    #     return None
    # item_short_name = naming.get_item_short_name(item)
    # splits = item_short_name.split('_')
    # return splits[SIDE_INDEX]
    pymel_item = get_pymel_item(item)
    normalized_side = naming_convention.get_side_from_name(
        pymel_item.nodeName(stripNamespace=True))
    return naming_convention._get_side_particle(normalized_side)


def get_namespace(py_node: PyNode) -> str:
    """
    Args:
        py_node: PyNode instance.

    Returns:
        item's namespace using builtin pymel method namespace() or '' if none
    """
    return py_node.namespace()
