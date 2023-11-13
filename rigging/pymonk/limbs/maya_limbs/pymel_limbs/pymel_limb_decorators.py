import pymel.core as pm


def unlock(func):
    """Decorator that unlocks self (PymelLimb)."""
    def inner(*args, **kwargs):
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
    def inner(self, *args, **kwargs):
        pm.lockNode(self.pymel_limb, lock=False)
        func(self, *args, **kwargs)
        pm.lockNode(self.pymel_limb, lock=True)
    inner.__name__ = func.__name__
    inner.__doc__ = func.__doc__
    return inner


def unlock_model(func):
    """Decorator that unlocks pymel_limbs."""
    def inner(self, *args, **kwargs):
        pm.lockNode(self.model, lock=False)
        result = func(self, *args, **kwargs)
        pm.lockNode(self.model, lock=True)
        return result
    inner.__name__ = func.__name__
    inner.__doc__ = func.__doc__
    return inner
