from smks_core.logging import LOGGER
from smks_core.rigging.pymonk.limbs.maya_limbs.maya_limb import MayaLimb
from smks_core.rigging.pymonk.limbs.maya_limbs.pymel_limbs.attribute_model import \
    AttributeModel

from smks_core.rigging.pymonk.limbs.maya_limbs.pymel_limbs.pymel_limb_attributes import \
    AttributesEnum


class PymelLimbUpdater(MayaLimb):
    """
    Class that make sure that scene pymel limbs are compatible with the latest
    state of development.
    """
    def __init__(self, pymel_limb):
        super(PymelLimbUpdater, self).__init__(pymel_limb)
        self._missing_attrs = []

    @property
    def missing_attrs(self):
        return self._missing_attrs

    def check_missing_attributes(self):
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
        else:
            LOGGER.info('No attribute from AttributesEnum.CREATION_ATTRIBUTES '
                        'seems to be missing! :)')

    def _guess_base_guide(self):
        first_guide = self.guides[0]
        for forbidden_part in ('tip_guide', 'up_guide'):
            assert forbidden_part not in first_guide.nodeName(), \
                f'Expected a base_guide without {forbidden_part} in its ' \
                f'name, got: {first_guide}.'
        return first_guide

    def _guess_tip_guide(self):
        tip_guide = [guide for guide in self.guides
                     if 'tip' in guide.nodeName()][0]
        assert tip_guide, f'Expected a tip_guide, got: {tip_guide}.'
        return tip_guide

    def _guess_up_guide(self):
        up_guide = [guide for guide in self.guides
                    if 'up' in guide.nodeName()][0]
        assert up_guide, f'Expected a tip_guide, got: {up_guide}.'
        return up_guide

    def add_missing_guide_attributes(self):
        LOGGER.info(f'Checking pymel_limb: {self.pymel_limb}...')
        settings = ((AttributesEnum.BASE_GUIDE, self._guess_base_guide),
                            (AttributesEnum.TIP_GUIDE, self._guess_tip_guide),
                            (AttributesEnum.UP_GUIDE, self._guess_up_guide))
        assert self.guides, f'Expected guides, got: {self.guides}'
        for attribute_model, find_method in settings:
            try:
                self._pymel_limb.get_attribute(attribute_model)
            except Exception as e:
                LOGGER.warning(str(e))
                guide = find_method()
                try:
                    self.connect_single_element(guide, attribute_model)
                except RuntimeError as e:
                    LOGGER.info(str(e))

    def run(self):
        for attribute_model in self.missing_attrs:
            LOGGER.info(f'Converting attr {attribute_model}...')
            assert isinstance(attribute_model, AttributeModel)
            self.add_limb_attribute(attribute_model)
