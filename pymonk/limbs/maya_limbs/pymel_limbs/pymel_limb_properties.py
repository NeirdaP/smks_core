# from smks_core.pymonk.limbs.maya_limbs.maya_limb import MayaLimb
# from smks_core.pymonk.limbs.maya_limbs.model.model_attribute import (
#     ModelAttribute)
#
#
# def is_model_attribute(attribute_name):
#     assert isinstance(attribute_name, ModelAttribute), (
#         f'Expected an attribute_name of type: ModelAttribute, got:'
#         f' {attribute_name} of type: {type(attribute_name)}.')
#
#
# def is_maya_limb(limb):
#     assert isinstance(limb, MayaLimb), (f'Expected a limb of type: MayaLimb, '
#                                         f'got: {limb} of type: {type(limb)}.')
from smks_core.pymonk.limbs.maya_limbs.pymel_limbs.typed_attributes import (
    BoolAttr)


def root_model_is_valid(limb):
    assert limb.root.model == 'root_limb', (
        f'Expected limb.root equal to: \'root_limb\', got: {limb.root}.')


def item_limb_property(attribute_name, item=None):
    """
    Create a settable property, triggering a Maya custom attribute on the limb.
    :param attribute_name:
    :type attribute_name:
    :param item:
    :type item: pm.Transform
    :return:
    :rtype:
    """
    # is_model_attribute(attribute_name)

    @property
    def pro(self):
        # is_maya_limb(self)  # TODO - Remove Later
        return self.get_element(attribute_name)

    @pro.setter
    def pro(self, item):
        # is_maya_limb(self)  # TODO - Remove Later
        if item is None:
            model_attribute = BoolAttr(attribute_name)
            self.add_attribute(model_attribute)
        else:
            self.connect_single_element(item, attribute_name)
    return pro


def item_root_limb_property(attribute_name: object, item: object = None) -> object:
    """
    Create a settable property, triggering a Maya custom attribute on root limb.
    :param attribute_name:
    :type attribute_name:
    :param item:
    :type item:
    :return:
    :rtype:
    """
    # is_model_attribute(attribute_name)

    @property
    def pro(self):
        # is_maya_limb(self)  # TODO - Remove Later
        root_model_is_valid(limb=self)  # TODO - Remove Later
        element = self.root.get_element(attribute_name)
        return element

    @pro.setter
    def pro(self, item):
        # is_maya_limb(self)  # TODO - Remove Later
        root_model_is_valid(limb=self)  # TODO - Remove Later
        if item is None:
            self.root.add_attribute(attribute_name, multi=False)
        else:
            self.root.connect_single_element(item, attribute_name)
    return pro
