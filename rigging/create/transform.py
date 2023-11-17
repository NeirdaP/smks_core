import pymel.core as pm

from smks_core.logging import LOGGER


def create_transform(transform_type, name='new_transform#', parent=None):
    """Create a transform node with the given transform type and name. If
    both new_transform and parent are joints, automatically connect parent's
    scale into new_transform's inverseScale attribute."""
    new_transform = pm.createNode(transform_type, name=name, parent=parent)
    if all([isinstance(_, pm.nt.Joint) for _ in (new_transform, parent)]):
        try:
            pm.connectAttr(parent.scale, new_transform.inverseScale)
        except Exception as e:
            LOGGER.warning(str(e))
    return new_transform
