from functools import wraps

import pymel.core as pm


def unlock(func):
    """Decorator that unlocks self (MayaLimbModel)."""

    @wraps(func)
    def inner(self, *args, **kwargs):
        # self = args[0]
        # pm.lockNode(self, lock=False)
        # result = func(*args, **kwargs)
        # pm.lockNode(self, lock=True)
        # return result
        try:
            return func(self, *args, **kwargs)  # Call the original function
        finally:
            pm.lockNode(self, lock=True)  # Ensure the model is relocked
    return inner


def unlock_model(func):
    """Decorator that unlocks pymel_limbs."""

    @wraps(func)
    def wrapper(self, *args, **kwargs):
        # pm.lockNode(self.model, lock=False)
        # result = func(self, *args, **kwargs)
        # pm.lockNode(self.model, lock=True)
        model = self.model
        pm.lockNode(model, lock=False)  # Unlock the model
        try:
            return func(self, *args, **kwargs)  # Call the original function
        finally:
            pm.lockNode(model, lock=True)  # Ensure the model is relocked
    return wrapper


def unlock_limb_model(func):
    """Decorator that unlocks MayaLimbModel."""
    @wraps(func)
    def wrapper(self, *args, **kwargs):
        model = self.limb.model
        pm.lockNode(model, lock=False)  # Unlock the model
        try:
            return func(self, *args, **kwargs)  # Call the original function
        finally:
            pm.lockNode(model, lock=True)  # Ensure the model is
    return wrapper


def unlock_root_model(func):
    """Decorator that unlocks MayaLimbModel."""
    @wraps(func)
    def wrapper(self, *args, **kwargs):
        model = self.root.model
        pm.lockNode(model, lock=False)  # Unlock the model
        try:
            return func(self, *args, **kwargs)  # Call the original function
        finally:
            pm.lockNode(model, lock=True)  # Ensure the model is
    return wrapper