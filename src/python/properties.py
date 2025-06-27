from smks_core.src.logging.singletons import LOGGER


def ctrl_property(name, val=None):
    """
    Add a settable property on controller
    Args:
        name: name of the property
        val: value

    Returns:
        new controller property
    """
    @property
    def pro(self):
        return getattr(self.controller, name)

    @pro.setter
    def pro(self, val):
        setattr(self.controller, name, val)
    return pro


def init_model_property(model, name, value=None):
    if not model:
        raise RuntimeError(f'No model: {model}')
    if not hasattr(model, name):
        model.__dict__[name] = value


def model_property(name, val=None):
    """
    Add a settable property on a model object.
    Args:
        name: name of the property
        val: value

    Returns:
        new property of self.model.

    """
    @property
    def pro(self):
        init_model_property(self.model, name, value=val)
        return getattr(self.model, name)

    if val is None:
        @pro.setter
        def pro(self, val):
            LOGGER.warning(f'Setting {name} ({type(name)}) to None.')
            if not self.model:
                raise RuntimeError(f'No self.models: {self.model}')
            setattr(self.model, name, val)
    else:
        @pro.setter
        def pro(self, val):
            if not self.model:
                raise RuntimeError(f'No self.models: {self.model}')
            setattr(self.model, name, val)
    return pro
