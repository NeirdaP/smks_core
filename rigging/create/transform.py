from smks_core.logging import LOGGER
import pymel.core as pm


def create_transform(transform_type, name='new_transform#', parent=None):
    """Create a transform node with the given transform type and name."""
    new_transform = pm.createNode(transform_type, name=name, parent=parent)
    LOGGER.debug('new_transform: {}'.format(new_transform))
    return new_transform
