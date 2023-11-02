from smks_core.logging import LOGGER
from smks_core.rigging.pymonk.limbs.maya_limbs.maya_limb_properties import (
    MayaLimbProperties)


class MayaLimbProgressManager(MayaLimbProperties):
    def __init__(self):
        super().__init__()
        self.handlers = set()

    @property
    def children(self):
        _children = tuple(self._LIMB_TYPE(model_child) for model_child in
                          self.get_models_children())
        return _children

    def add_handler(self, handler):
        """
        Add a handler to the list of handlers associated with this asset.

        Args:
            handler: The handler to be added to the list.
        """
        self.handlers.add(handler)
        for child in self.children:
            child.add_handler(handler)

    def remove_handler(self, handler):
        self.handlers.remove(handler)

    def add_handlers(self, handlers):
        self.handlers.update(handlers)

    def run_progress_handlers(self):
        """
        Run every declared handler method (without any argument passed.)
        This is used to notify progress of a given task.
        """
        if not self.handlers:
            raise RuntimeError(f'Expected at least 1 handler, '
                               f'got: {self.handlers}')
        for handler in self.handlers:
            LOGGER.info(f'- {self} running progress handler: {handler}'
                        f' {type(handler)}')
            handler()
