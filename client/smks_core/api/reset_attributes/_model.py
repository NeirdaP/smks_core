from smks_core.src.logging.singletons import LOGGER
from smks_core.src.qt.dialogs.reset_attributes_widget import BASE_XFORMS


class ResetAttributesModel:
    """Reset Attributes UI."""

    def __init__(self):
        """Constructor."""
        self.ignored_xforms = str(BASE_XFORMS)
        self.exceptions = []

        self._reset_translates = True
        self._reset_rotates = True
        self._reset_scales = True
        self._reset_user_defined = True

    @property
    def reset_translates(self):
        return self._reset_translates

    @property
    def reset_rotates(self):
        return self._reset_rotates

    @property
    def reset_scales(self):
        return self._reset_scales

    @property
    def reset_user_defined(self):
        return self._reset_user_defined

    @property
    def ignored_channels(self):
        ignored_channels = []
        for _ in (self.reset_translates, self.reset_rotates,
                  self.reset_scales, self.reset_user_defined):
            if not _:
                ignored_channels.extend(_)
        LOGGER.info(f'ignored_channels: {ignored_channels}')
        return ignored_channels

    def set_reset_translates(self, state: bool):
        self._reset_translates = state
        LOGGER.info(f'self.reset_translates: {self.reset_translates}')

    def set_reset_rotates(self, state: bool):
        self._reset_rotates = state
        LOGGER.info(f'self.reset_rotates: {self.reset_rotates}')


    def set_reset_scales(self, state: bool):
        self._reset_scales = state
        LOGGER.info(f'self.reset_scales: {self.reset_scales}')


    def set_reset_user_defined_attributes(self, state: bool):
        self._reset_user_defined = state
        LOGGER.info(f'self.reset_user_defined: {self.reset_user_defined}')
