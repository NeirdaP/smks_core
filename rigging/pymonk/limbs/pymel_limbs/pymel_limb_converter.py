from smks_core.logging import LOGGER

from smks_core.rigging.pymonk.limbs.pymel_limbs.pymel_limb_attributes import \
    AttributesEnum


class PymelLimbConverter(object):
    """
    Class that make sure that scene pymel limbs are compatible with the latest
    state of development.
    """
    def __init__(self, pymel_limb):
        self._pymel_limb = pymel_limb
        self._missing_attrs = []

    @property
    def pymel_limb(self):
        return self._pymel_limb

    @property
    def missing_attrs(self):
        return self._missing_attrs

    def check(self):
        LOGGER.info(f'Checking pymel_limb: {self.pymel_limb}...')
        self._missing_attrs = []
        for attr in AttributesEnum.CREATION_ATTRIBUTES:
            try:
                self._pymel_limb.get_attribute(attr)
            except Exception as e:
                LOGGER.warning(str(e))
                self._missing_attrs.append(attr)
        if self.missing_attrs:
            LOGGER.warning(f'Found {len(self.missing_attrs)} missing '
                           f'attributes.')

    def convert(self):
        for attr in self.missing_attrs:
            LOGGER.info(f'Converting attr {attr}...')
