from smks_core.maya.rigging.pymonk.limbs.maya_limbs.model.model_attribute import \
    ModelAttribute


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
    assert isinstance(attribute_name, ModelAttribute), (
        f'Expected an attribute_name of type: ModelAttribute, got:'
        f' {attribute_name} of type: {type(attribute_name)}.')
    @property
    def pro(self):
        return self.get_element(attribute_name)

    @pro.setter
    def pro(self, item):
        if item is None:
            self.add_attribute(attribute_name, multi=False)
        else:
            self.connect_single_element(item, attribute_name)
    return pro


def item_root_limb_property(attribute_name: object, item: object = None) -> object:
    """
    Create a settable property, linked to pymel_limbs instance.
    :param attribute_name:
    :type attribute_name:
    :param item:
    :type item:
    :return:
    :rtype:
    """
    assert isinstance(attribute_name, ModelAttribute), (
        f'Expected an attribute_name of type: ModelAttribute, got:'
        f' {attribute_name} of type: {type(attribute_name)}.')
    @property
    def pro(self):
        assert self.root.model == 'root_limb', (
            f'Expected self.root equal to: \'root_limb\', got: {self.root}.')
        element = self.root.get_element(attribute_name)
        return element

    @pro.setter
    def pro(self, item):
        if item is None:
            self.root.add_attribute(attribute_name, multi=False)
        else:
            self.root.connect_single_element(item, attribute_name)
    return pro
