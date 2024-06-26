from smks_core.maya.pymel.get import list_virtual_instances
from smks_core.pymonk.limbs.maya_limbs.model.maya_limb_model import (
    MayaLimbModel)
from smks_core.python.time import measure_elapsed_time


@measure_elapsed_time
def list_limb_models(id_attr='pymel_limb', id_attr_type='bool'):
    """
    Args:
        id_attr: name of the id attribute (defaults to 'pymel_limb').
        id_attr_type: type of the id attribute (defaults to 'bool').

    Returns:
        list of all MayaLimbModel instances in the scene.
    """
    return list_virtual_instances(MayaLimbModel, id_attr, id_attr_type)
