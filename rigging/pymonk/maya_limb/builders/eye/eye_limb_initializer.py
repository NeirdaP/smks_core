from smks_core.rigging.create.shape import create_axes_locator_shape

from smks_core.rigging.pymonk.maya_limb.pymel_limb_attributes import \
    AttributesEnum
from smks_core.rigging.pymonk.maya_limb.builders.base.base_limb_initializer \
    import BaseLimbInitializer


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

    def __init__(self, pymel_limb, limb_settings, global_index):
        super(EyeLimbInitializer, self).__init__(pymel_limb, limb_settings,
                                                 global_index)
        self._set_eye_shape()
        self._set_definition(limb_settings.definition)
