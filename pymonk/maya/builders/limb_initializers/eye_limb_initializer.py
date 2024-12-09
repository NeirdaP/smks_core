from smks_core.maya.nodes.create.dag import create_axes_locator_shape
from smks_core.pymonk.limbs.settings.body_limbs import Eye

from smks_core.pymonk.maya.builders.limb_initializers._eye_core_limb_init\
    import EyeCoreLimbInit
from smks_core.pymonk.maya.builders.limb_initializers._eye_cornea_limb_init\
    import EyeCorneaLimbInit
from smks_core.pymonk.maya.builders.limb_initializers._eye_eyeball_limb_init\
    import EyeEyeballLimbInit
from smks_core.pymonk.maya.builders.limb_initializers._eye_iris_limb_init\
    import EyeIrisLimbInit
from smks_core.pymonk.maya.builders.limb_initializers._eye_pupil_limb_init\
    import EyePupilLimbInit
from smks_core.pymonk.maya.builders.limb_initializers._eye_specular_limb_init\
    import EyeSpecularLimbInit

from smks_core.pymonk.maya.limb_attributes import LimbAttribute
from smks_core.pymonk.maya.builders.limb_initializers.limb_initializer import (
    LimbInitializer)


class EyeLimbInitializer(LimbInitializer):

    def _set_eye_shape(self):
        create_axes_locator_shape(self.limb.model)

    def _set_definition(self, definition):
        definition_attribute_model = LimbAttribute.DEFINITION
        definition_attribute_model.dv = definition

        new_attr = self.limb.attribute.add(definition_attribute_model)
        assert new_attr, f'Expected a new_attr, got: {new_attr}.'
        # value = self.get_attribute_value(LimbAttribute.DEFINITION)

        value = self.limb.definition
        assert value == definition, (f'Expected that the new_attr\'s'
                                     f'value be: {definition}, 'f'got: '
                                     f'{value}.')
        # self.pymel_limbs.addAttr(
        #     AttributesEnum.DEFINITION, attributeType='short',
        #     hasMinValue=True, minValue=1, dv=definition)

    # @property
    # def buildable_parts(self):
    #     """
    #     buildable parts
    #
    #     :return: every part than can be built including core
    #     :rtype: list
    #     """
    #     return [part for part in self.parts if self.build_filter.get(part)]

    def __init__(self, limb, limb_settings: Eye):
        super().__init__(limb, limb_settings)

        self._set_eye_shape()
        self._set_definition(limb_settings.definition)

        parts = (EyeCoreLimbInit,
                 EyeCorneaLimbInit,
                 EyeEyeballLimbInit,
                 EyeIrisLimbInit,
                 EyePupilLimbInit,
                 EyeSpecularLimbInit)

        for part_class in parts:
            part = part_class(limb, limb_settings)
            part.create_control_attributes()

        # self.core = CoreEyeBuilder(self, models, limb_settings)
        # self.cornea = CorneaBuilder(self, models, limb_settings)
        # self.eyeball = EyeballBuilder(self, models, limb_settings)
        # self.iris = IrisBuilder(self, models, limb_settings)
        # self.pupil = PupilBuilder(self, models, limb_settings)
        # self.specular = SpecularBuilder(self, models, limb_settings)
        #
        # self.parts = (self.core,
        #               self.cornea,
        #               self.eyeball,
        #               self.iris,
        #               self.pupil,
        #               self.specular,
        #               # self.eyelid,
        #               )
        #
        # self.build_filter = {self.core: True,
        #                      self.cornea: True,
        #                      self.eyeball: True,
        #                      self.iris: True,
        #                      self.pupil: True,
        #                      self.specular: True,
        #                      #self.eyelid: True,
        #                     }
        #
        # for part in self.buildable_parts:
        #     LOGGER.debug(f'Creating control attribute for part {part}')
        #     part.create_control_attributes()
