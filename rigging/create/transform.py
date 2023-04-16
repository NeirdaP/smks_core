from smks_core.logging import LOGGER
import pymel.core as pm


def create_transform(transform_type, name='new_transform#', parent=None):
    """Create a transform node with the given transform type and name."""
    new_transform = pm.createNode(transform_type, name=name, parent=parent)
    LOGGER.info(f'Checking if both {parent} and  {new_transform} are joints.')
    if isinstance(new_transform, pm.nt.Joint) and isinstance(
            parent, pm.nt.Joint):
        LOGGER.info(f'Both {parent} and  {new_transform} are joints.')
        LOGGER.info(f'Connecting {parent.scale} > '
                    f'{new_transform.inverseScale}')
        try:
            pm.connectAttr(parent.scale, new_transform.inverseScale)
        except Exception as e:
            LOGGER.warning(str(e))
    LOGGER.debug('new_transform: {}'.format(new_transform))
    return new_transform
