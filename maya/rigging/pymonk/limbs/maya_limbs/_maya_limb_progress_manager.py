from smks_core.maya.rigging.pymonk.limbs.maya_limbs._maya_limb_properties import (
    _MayaLimbProperties)


class _MayaLimbProgressManager(_MayaLimbProperties):
    def __init__(self):
        super().__init__()
        self.handlers = set()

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
        for handler in self.handlers:
            handler()
