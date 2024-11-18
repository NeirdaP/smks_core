from smks_core.logging import LOGGER
from smks_core.pymonk.assets.maya.limbs._maya_limb_progress_manager import \
    _MayaLimbProgressManager
from smks_core.pymonk.assets.maya.limbs.extended_maya_limb import (
    ExtendedMayaLimb)
from smks_core.maya.attributes.custom_attribute import (
    CustomAttribute)

from smks_core.pymonk.assets.maya.limbs.models.attribute_registry import (
    AttributeRegistry)
from smks_core.pymonk.assets.maya.limbs.settings.limb_settings_registry import \
    LimbSettingsRegistry
from smks_core.pymonk.assets.maya.limbs.settings.tools import \
    get_limb_settings_names
from smks_core.python.lists import print_list


class MayaLimbModelUpdater(_MayaLimbProgressManager):
    """
    Class that make sure that scene MayaLimbModels hold every attribute
    necessary to stay compatible with the latest state of development.
    """
    def __init__(self, model):
        super().__init__()
        self._model = model
        self._missing_attrs = []

    @property
    def model(self):
        return self._model

    @property
    def missing_attrs(self):
        return self._missing_attrs

    def check_missing_attributes(self):
        self._missing_attrs = []
        for attr in AttributeRegistry.CREATION_ATTRIBUTES:
            try:
                self.get_attribute(attr)
            except Exception as e:
                LOGGER.warning(str(e))
                self._missing_attrs.append(attr)
        if self.missing_attrs:
            LOGGER.warning(f'Found {len(self.missing_attrs)} missing '
                           f'attributes.')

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

    def _guess_build_type(self):
        limb_label = self.model.otherType.get()
        if limb_label in get_limb_settings_names():
            return limb_label  # use limb_label as build_type
        else:
            return 'custom'  # set as custom by default

    def add_missing_guide_attributes(self):
        settings = ((AttributeRegistry.BASE_GUIDE, self._guess_base_guide),
                    (AttributeRegistry.TIP_GUIDE, self._guess_tip_guide),
                    (AttributeRegistry.UP_GUIDE, self._guess_up_guide),
                    (AttributeRegistry.BUILD_TYPE, self._guess_build_type))
        assert self.guides, f'Expected guides, got: {self.guides}'
        for attribute_model, find_method in settings:
            try:
                self._model.get_attribute(attribute_model)
            except Exception as e:
                LOGGER.warning(str(e))
                guide = find_method()
                try:
                    self.connect_single_element(guide, attribute_model)
                except RuntimeError as e:
                    LOGGER.info(str(e))

    def run(self):
        LOGGER.info(f'self: {self}')
        print_list(self.missing_attrs, 'missing_attr')
        for attribute_model in self.missing_attrs:
            LOGGER.info(f'Converting attr {attribute_model}...')
            assert isinstance(attribute_model, CustomAttribute)
            self.add_limb_attribute(attribute_model)
