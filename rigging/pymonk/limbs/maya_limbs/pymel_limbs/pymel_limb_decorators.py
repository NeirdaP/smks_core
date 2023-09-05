import pymel.core as pm

from smks_core.logging import LOGGER


def unlock(func):
    """Decorator that unlocks self (PymelLimb)."""
    LOGGER.debug(f'func: {func}')

    def inner(*args, **kwargs):
        LOGGER.debug(f'args: {args}')
        LOGGER.debug(f'kwargs: {kwargs}')
        self = args[0]
        pm.lockNode(self, lock=False)
        result = func(*args, **kwargs)
        pm.lockNode(self, lock=True)
        return result

    inner.__name__ = func.__name__
    inner.__doc__ = func.__doc__
    return inner


def unlock_pymel_limb(func):
    """Decorator that unlocks pymel_limbs."""
    LOGGER.debug(f'func: {func}')

    def inner(self, *args, **kwargs):
        LOGGER.debug(f'self: {self}')
        LOGGER.debug(f'args: {args}')
        LOGGER.debug(f'kwargs: {kwargs}')
        LOGGER.debug(f'Unlocking pymel_limbs: {self.pymel_limb}, for func:'
                    f' {func.__name__}...')
        pm.lockNode(self.pymel_limb, lock=False)
        func(self, *args, **kwargs)
        pm.lockNode(self.pymel_limb, lock=True)

    inner.__name__ = func.__name__
    inner.__doc__ = func.__doc__
    return inner


def unlock_model(func):
    """Decorator that unlocks pymel_limbs."""
    LOGGER.debug(f'func: {func}')

    def inner(self, *args, **kwargs):
        LOGGER.debug(f'self: {self}')
        LOGGER.debug(f'args: {args}')
        LOGGER.debug(f'kwargs: {kwargs}')
        LOGGER.debug(f'Unlocking model: {self.model}, for func:'
                     f' {func.__name__}...')
        pm.lockNode(self.model, lock=False)
        result = func(self, *args, **kwargs)
        pm.lockNode(self.model, lock=True)
        return result

    inner.__name__ = func.__name__
    inner.__doc__ = func.__doc__
    return inner
