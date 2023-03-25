from smks_core.logging import LOGGER
from smks_core.rigging.create.shape import create_axes_locator_shape

from smks_core.rigging.pymonk.maya_limb.pymel_limb_attributes import \
    AttributesEnum
from smks_core.rigging.pymonk.maya_limb.builders.limb_initializers\
    .base_limb_initializer \
    import BaseLimbInitializer
from smks_core.rigging.pymonk.maya_limb.builders.eye.core import Core
from smks_core.rigging.pymonk.maya_limb.builders.eye.cornea import Cornea
from smks_core.rigging.pymonk.maya_limb.builders.eye.eyeball import Eyeball
from smks_core.rigging.pymonk.maya_limb.builders.eye.iris import Iris
from smks_core.rigging.pymonk.maya_limb.builders.eye.pupil import Pupil
from smks_core.rigging.pymonk.maya_limb.builders.eye.specular import Specular


class EyeLimbInitializer(BaseLimbInitializer):
    def _set_eye_shape(self):
        create_axes_locator_shape(self.pymel_limb)

    def _set_definition(self, definition):
        new_attr = self.pymel_limb.add_attr('short', AttributesEnum.DEFINITION,
                                            min_value=1, dv=definition)
        print(f'new_attr: {new_attr}')
        assert new_attr
        assert new_attr.get() == definition
        # self.pymel_limb.addAttr(
        #     AttributesEnum.DEFINITION, attributeType='short',
        #     hasMinValue=True, minValue=1, dv=definition)

    @property
    def buildable_parts(self):
        """
        buildable parts

        :return: every part than can be built including core
        :rtype: list
        """
        return [part for part in self.parts if self.build_filter.get(part)]

    def __init__(self, pymel_limb, limb_settings, global_index):
        super(EyeLimbInitializer, self).__init__(pymel_limb, limb_settings,
                                                 global_index)

        self._set_eye_shape()
        self._set_definition(limb_settings.definition)

        self.core = Core(pymel_limb, limb_settings, self)
        self.cornea = Cornea(pymel_limb, limb_settings, self)
        self.eyeball = Eyeball(pymel_limb, limb_settings, self)
        self.iris = Iris(pymel_limb, limb_settings, self)
        self.pupil = Pupil(pymel_limb, limb_settings, self)
        self.specular = Specular(pymel_limb, limb_settings, self)

        self.parts = (
            self.core,
            self.cornea,
            self.eyeball,
            self.iris,
            self.pupil,
            self.specular,
            # self.eyelid,
        )

        self.build_filter = {
            self.core: True,
            self.cornea: True,
            self.eyeball: True,
            self.iris: True,
            self.pupil: True,
            self.specular: True,
            # self.eyelid: True,
        }

        for part in self.buildable_parts:
            LOGGER.info(f'Creating control attribute for part {part}')
            part.create_control_attributes()
