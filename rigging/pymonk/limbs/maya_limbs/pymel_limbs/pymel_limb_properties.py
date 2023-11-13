from smks_core.logging import LOGGER


def item_limb_property(attribute_name, item=None):
    """
    Create a settable property, linked to pymel_limbs instance.
    :param attribute_name:
    :type attribute_name:
    :param item:
    :type item: pm.Transform
    :return:
    :rtype:
    """
    LOGGER.debug(f'Adding limbs property: {attribute_name}...')

    @property
    def pro(self):
        return self.pymel_limb.get_connected_element(attribute_name)

    @pro.setter
    def pro(self, item):
        # setattr(self.pymel_limbs, name, val)

        if item is None:
            self.pymel_limb.add_attribute(attribute_name, multi=False)
        else:
            self.pymel_limb.connect_single_element(item, attribute_name)

    LOGGER.debug(f'Returning pro: {pro}')
    return pro


def item_root_limb_property(attribute_name, item=None):
    """
    Create a settable property, linked to pymel_limbs instance.
    :param attribute_name:
    :type attribute_name:
    :param item:
    :type item:
    :return:
    :rtype:
    """
    LOGGER.info(f'Adding limbs property: {attribute_name}...')

    @property
    def pro(self):
        assert self.root.model == 'root_limb', (
            f'Expected self.root equal to: \'root_limb\', got: {self.root}.')
        # return self.root.model.get_connected_element(attribute_name)
        element = self.root.get_element(attribute_name)
        LOGGER.info(f'element: {element}')
        return element

    @pro.setter
    def pro(self, item):
        # setattr(self.pymel_limbs, name, val)

        if item is None:
            LOGGER.info(f'Adding new empty root attribute: {attribute_name}...')
            self.root.add_attribute(attribute_name, multi=False)
        else:
            LOGGER.info(f'Connecting single element: {item} to root attribute: '
                        f'{attribute_name}...')
            self.root.connect_single_element(item, attribute_name)

    LOGGER.debug(f'Returning pro: {pro}')
    return pro
