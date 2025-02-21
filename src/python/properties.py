from smks_core.src.logging import LOGGER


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


def view_property(name):
    """
    Add a read-only property on view
    Args:
        name: name of the property

    Returns:
        New property
    """
    @property
    def pro(self):
        if not self.view:
            raise RuntimeError(f'No self.view: {self.view}')
        return getattr(self.view, name)
    return pro


def limb_loc_property(name, val=None):
    """
    Add a settable property on pymel_limb
    Args:
        name: name of the property
        val: value

    Returns:
        new pymel_limb property
    """
    @property
    def pro(self):
        LOGGER.debug(f'Getting {name} ({type(name)}) val...')
        if not self.pymel_limb:
            raise RuntimeError(f'No self.eye_loc: {self.pymel_limb}')
        return self.pymel_limb.get_value(name)

    if val is None:
        @pro.setter
        def pro(self, val):
            LOGGER.warning(f'Setting {name} ({type(name)}) to None.')
            if not self.pymel_limb:
                raise RuntimeError(f'No self.eye_loc: {self.pymel_limb}')
            self.pymel_limb.set_value(name, val)
    else:
        @pro.setter
        def pro(self, val):
            LOGGER.debug(f'Setting {name} ({type(name)}) to val: {val} '
                         f'({type(val)}).')
            LOGGER.debug(f'self.eye_loc: {self.pymel_limb} '
                         f'({type(self.pymel_limb)})')
            if not self.pymel_limb:
                raise RuntimeError(f'No self.eye_loc: {self.pymel_limb}')
            self.pymel_limb.set_value(name, val)

            LOGGER.debug('Getting output_val back...')
            output_val = self.pymel_limb.get_value(name)
            LOGGER.debug(f'output_val: {output_val}')
    return pro
