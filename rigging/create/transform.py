import pymel.core as pm

from smks_core.logging import LOGGER


def create_transform(transform_type, name='new_transform#', parent=None):
    """Create a transform node with the given transform type and name."""
    new_transform = pm.createNode(transform_type, name=name, parent=parent)
    LOGGER.debug(f'Checking if both {parent} and  {new_transform} are joints '
                 f'to connect inverseScale attribute...')
    if isinstance(new_transform, pm.nt.Joint) and isinstance(
            parent, pm.nt.Joint):
        LOGGER.debug(f'Both {parent} and  {new_transform} are joints.')
        LOGGER.debug(f'Connecting {parent.scale} > '
                     f'{new_transform.inverseScale}')
        try:
            pm.connectAttr(parent.scale, new_transform.inverseScale)
        except Exception as e:
            LOGGER.warning(str(e))
    LOGGER.debug('new_transform: {}'.format(new_transform))
    return new_transform
