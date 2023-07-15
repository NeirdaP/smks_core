import pymel.core as pm
from smks_core.logging import LOGGER
from smks_core.rigging.pymonk.limbs.maya_limbs.maya_limb_hierarchy_manager \
    import MayaLimbHierarchyManager
from smks_core.rigging.pymonk.limbs.maya_limbs.pymel_limbs.attribute_model \
    import AttributeModel
from smks_core.rigging.pymonk.limbs.maya_limbs.pymel_limbs.pymel_limb_attributes import \
    AttributesEnum as Ae
from smks_core.rigging.pymonk.limbs.maya_limbs.pymel_limbs. \
    pymel_limb_decorators import unlock_pymel_limb, unlock_model
from smks_core.rigging.pymonk.limbs.maya_limbs.pymel_limbs.pymel_limb_exceptions import \
    MissingPymelLimbAttributeError
from smks_core.utils.maya.attributes import add_attr


class MayaLimbAttributeManager(MayaLimbHierarchyManager):
    """
    Class that controls a Maya PymelLimb's hierarchy (considered a model)
    """
    def __init__(self, model=None, limb_settings=None, parent=None):
        super(MayaLimbAttributeManager, self).__init__(
            model=model, limb_settings=limb_settings, parent=parent)

    def get_attribute(self, attribute_name):
        """
        :param attribute_name: attribute name
        :type attribute_name: str
        :return: a Maya Attribute of self.pymel_limb
        :rtype: pm.Attribute
        :raises:
            PymelLimbAttributeError: if attribute does not exist
        """
        return self.model.get_attribute(attribute_name)

    @unlock_model
    def add_limb_attribute(self, attribute_model):
        """
        Add a new attribute to self (PymelLimb) and set its default value.
        :param attribute_model:
        :type attribute_model: AttributeModel
        :return: newly created Pymel attribute.
        :rtype: pm.Attribute
        """
        assert (isinstance(attribute_model, AttributeModel)), \
            f'Expected an AttributeModel, got: {attribute_model} (type: ' \
            f'{type(attribute_model)})'
        attr_type = attribute_model.attribute_type
        assert attr_type, f'Expected an attr_type, got: {attr_type}.'
        kwargs = attribute_model.get_kwargs()
        LOGGER.debug(f'kwargs: {kwargs}')
        limb_settings = self.limb_settings
        LOGGER.debug(f'Getting default value from limb_settings '
                     f'{limb_settings}...')
        try:
            dv = getattr(limb_settings, attribute_model)
            LOGGER.debug(f'dv: {dv}')
            kwargs['dv'] = dv
        except AttributeError as e:
            LOGGER.info(f'No default value for attribute {attribute_model} in '
                        f'limb_settings: {limb_settings}.')
        return add_attr(self.model, attr_type, str(attribute_model),
                        **kwargs)

    def add_attribute(self, attribute_model, multi=True):
        """
        Add a new multi attribute for element connection to PymelLimb
        :return: pymel instance of an attribute
        :rtype: pm.Attribute
        """
        if multi:
            self.add_limb_attribute(attribute_model)
        else:
            self.add_limb_attribute(attribute_model)
        return self.get_attribute(attribute_model)

    @staticmethod
    def get_any_attribute(node, attribute_name):
        """
        :param node: maya node
        :type node:
        :param attribute_name: attribute name
        :type attribute_name: str
        :return: Pymel Attribute
        :rtype: pm.Attribute
        """
        return pm.Attribute(f'{node}.{attribute_name}')

    def get_attribute_value(self, attribute_model):
        model = self.model
        LOGGER.info(f'Getting value from model attribute: '
                    f'{model}.{attribute_model}...')
        assert (isinstance(attribute_model, AttributeModel)), \
            f'Expected an AttributeModel, got: {attribute_model} (type: ' \
            f'{type(attribute_model)})'
        if attribute_model == Ae.SIDE:
            value = model.get_side_name()
        else:
            attribute = self.get_attribute(attribute_model)
            value = attribute.get()
        LOGGER.info(f'Returning value: {value} from {model}.{attribute_model}.')
        return value

    def get_attribute_or_default_value(self, attribute_model):
        """
        Get the attribute's value from the PymelLimb, unless the attribute is
        missing, in which case the default value from LimbSettings will be
        returned.
        :param attribute_model: attribute model instance.
        :type attribute_model: AttributeModel
        :return: value
        :rtype: Any
        """
        try:
            LOGGER.info('Trying to return value from attribute'
                        f' {attribute_model}...')
            return self.get_attribute_value(attribute_model)
        except MissingPymelLimbAttributeError as e:
            LOGGER.warning(f'{str(e)}. Adding it as a new attribute '
                           f'to {self.model}...')
            self.add_limb_attribute(attribute_model)
            return self.get_attribute_value(attribute_model)
