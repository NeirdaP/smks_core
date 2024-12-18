from smks_core.logging import LOGGER
from smks_core.pymonk.limbs.base_limb_extension import BaseLimbExtension


class LimbProgressManager(BaseLimbExtension):
    """
    A manager class for handling progress updates in Maya limb operations.

    This class extends `_MayaLimbProperties` and manages a set of handlers
    that can be used to track the progress of various tasks. Handlers can
    be added, removed, and executed to provide progress updates.

    Attributes:
        handlers (set): A set of handler functions that are called to notify
                        progress of a given task.

    Methods:
        add_handler(handler):
            Add a handler to the list of handlers associated with this asset.

        remove_handler(handler):
            Remove a handler from the list of handlers associated with this
            asset.

        add_handlers(handlers):
            Add multiple handlers to the list of handlers associated with this
            asset.

        run_progress_handlers():
            Run every declared handler method (without any argument passed).
            This is used to notify progress of a given task.
    """
    def __init__(self, limb):
        """

        Args:
            limb: Limb instance
        """
        super().__init__(limb)
        self.handlers = set()

    def add_handler(self, handler):
        """
        Add a handler to the list of handlers associated with this asset.

        Args:
            handler: The handler to be added to the list.
        """
        self.handlers.add(handler)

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
            LOGGER.info(f'Running hanlder: {handler}')
            handler()
