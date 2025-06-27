from smks_core.src.logging.singletons import LOGGER
from smks_core.src.maya.nodes.attributes.custom_attribute import CustomAttribute
from smks_core.src.maya.nodes.attributes.get.pymel import (
    get_pymel_attribute_instance)
from smks_core.src.maya.nodes.attributes.utils import add_model_attribute

from smks_core.src.pymonk.core.maya.limbs.attributes.limb_attributes import LimbAttribute
from smks_core.src.linguistics.english.tools import print_list


class MayaLimbModelUpdater(object):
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

    # def _guess_base_guide(self):
    #     first_guide = self.guides[0]
    #     for forbidden_part in ('tip_guide', 'up_guide'):
    #         assert forbidden_part not in first_guide.nodeName(), \
    #             f'Expected a base_guide without {forbidden_part} in its ' \
    #             f'name, got: {first_guide}.'
    #     return first_guide
    #
    # def _guess_tip_guide(self):
    #     tip_guide = [guide for guide in self.guides
    #                  if 'tip' in guide.nodeName()][0]
    #     assert tip_guide, f'Expected a tip_guide, got: {tip_guide}.'
    #     return tip_guide
    #
    # def _guess_up_guide(self):
    #     up_guide = [guide for guide in self.guides
    #                 if 'up' in guide.nodeName()][0]
    #     assert up_guide, f'Expected a tip_guide, got: {up_guide}.'
    #     return up_guide
    #
    # def _guess_build_type(self):
    #     limb_label = self.model.otherType.get()
    #     return get_build_type_from_limb_label(limb_label)



    # def add_missing_guide_attributes(self):
    #     """
    #     Deprecated
    #     Returns:
    #
    #     """
    #     settings = (
    #         (LimbAttribute.BASE_GUIDE, self._guess_base_guide),
    #         (LimbAttribute.TIP_GUIDE, self._guess_tip_guide),
    #         (LimbAttribute.UP_GUIDE, self._guess_up_guide),
    #     )
    #     assert self.guides, f'Expected guides, got: {self.guides}'
    #     for attribute_model, find_method in settings:
    #         try:
    #             self._model.get_attribute(attribute_model)
    #         except Exception as e:
    #             LOGGER.warning(str(e))
    #             guide = find_method()
    #             try:
    #                 self.connect_single_element(guide, attribute_model)
    #             except RuntimeError as e:
    #                 LOGGER.info(str(e))

    def get_missing_attributes(self):
        self._missing_attrs = []
        for attr in LimbAttribute.CREATION_ATTRIBUTES:
            try:
                get_pymel_attribute_instance(self.model, attr)
            except Exception as e:
                LOGGER.warning(str(e))
                self._missing_attrs.append(attr)

    def add_missing_creation_attributes(self):
        LOGGER.info(f'Adding {len(self.missing_attrs)} missing attributes.')
        print_list(self.missing_attrs, 'missing_attr')
        for attribute_model in self.missing_attrs:
            LOGGER.info(f'Converting attr {attribute_model}...')
            assert isinstance(attribute_model, CustomAttribute)
            # self.add_limb_attribute(attribute_model)
            add_model_attribute(f'{self.model}', attribute_model)

    def run(self):
        LOGGER.info(f'self: {self}')
        LOGGER.info(f'self: {self.model}')
        self.get_missing_attributes()
        if self.missing_attrs:

            self.add_missing_creation_attributes()
            # try:
            #     self.add_missing_guide_attributes()
            #     self.report.add_success(limb_model)
            # except Exception as e:
            #     LOGGER.warning(str(e))
            #     self.report.add_exception(e)
