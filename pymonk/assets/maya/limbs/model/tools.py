from maya import cmds

from smks_core.maya.pymel.virtual_instances.get import list_virtual_instances

from smks_core.pymonk.assets.maya.limbs.model.constants import (ID_ATTR,
                                                                ID_ATTR_TYPE)
from smks_core.pymonk.assets.maya.limbs.model.maya_limb_model import (
    MayaLimbModel)

from smks_core.python.time import measure_elapsed_time


@measure_elapsed_time
def list_limb_models():
    """
    Returns:
        list of all MayaLimbModel instances in the scene.
    """
    return list_virtual_instances(MayaLimbModel, ID_ATTR, ID_ATTR_TYPE)


def is_limb_model(node_name: str):
    """
    Args:
        node_name: name of the node to identify as a limb model.

    Returns:
        True is given node is a MayaLimbModel and False otherwise.
    """
    if not cmds.objExists(node_name):
        raise NameError(f'Maya node {node_name} doest not exist.')
    attr = f'{node_name}.{ID_ATTR}'

    try:
        if cmds.getAttr(attr, type=True) == ID_ATTR_TYPE:
            return True
        else:
            return False
    except ValueError as e:
        return False
