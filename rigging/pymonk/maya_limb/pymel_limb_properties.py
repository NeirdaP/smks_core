from smks_core.logging import LOGGER
from .pymel_limb_attributes import AttributesEnum


def item_limb_property(attribute_name, item=None):
    """
    Create a settable property, linked to pymel_limb instance.

    :return: class property
    :rtype: property
    """
    LOGGER.debug('Adding limb property: {}...'.format(attribute_name))

    @property
    def pro(self):
        return self.pymel_limb.get_connected_element(attribute_name)

    @pro.setter
    def pro(self, item):
        # setattr(self.pymel_limb, name, val)

        if item is None:
            self.pymel_limb.add_multi_attribute(attribute_name)
        else:
            self.pymel_limb.connect_element(
                item, attribute_name,
                element_plug_attribute_name=AttributesEnum.PYMEL_LIMB_PLUG)

    LOGGER.debug('Returning pro: {}'.format(pro))
    return pro
