from smks_core.logging import LOGGER
from smks_core.rigging.pymonk.limbs.limb_settings import LimbSettings

from smks_core.utils.maya.attributes import add_attr

from smks_core.rigging.pymonk.limbs.maya_limbs.pymel_limbs.\
    pymel_limb_attributes import \
    AttributeModel
from smks_core.rigging.pymonk.limbs.maya_limbs.pymel_limbs.\
    pymel_limb_decorators import unlock_pymel_limb
from smks_core.rigging.pymonk.limbs._abstract_limb import _AbstractLimb
from smks_core.rigging.pymonk.settings.pymonk_enum import PymonkEnum


class _AbstractMayaLimb(_AbstractLimb):
    """
    Class that controls a Maya PymelLimb (considered a model)
    """

    @classmethod
    def recursively_get_root_limb(cls, limb):
        """
        Recursively return the highest limbs of type root of the chain
        (Bottom-up method)
        :param limb:
        :type limb:
        :return:
        :rtype:
        """
        if limb.parent_limb is None and limb.type == PymonkEnum.ROOT:
            return limb
        else:
            return cls.recursively_get_root_limb(limb.parent_limb)

    def __init__(self, pymel_limb):
        super(_AbstractLimb, self).__init__()
        self._pymel_limb = None
        self.pymel_limb = pymel_limb
        self._limb_settings = LimbSettings.get_from_pymel_limb(self.pymel_limb)

    @property
    def limb_settings(self):
        return self._limb_settings

    @unlock_pymel_limb
    def set_parent(self, *args, **kwargs):
        return self.pymel_limb.setParent(*args, **kwargs)

    def get_attribute(self, attribute_name):
        """
        :param attribute_name: attribute name
        :type attribute_name: str
        :return: a Maya Attribute of self.pymel_limb
        :rtype: pm.Attribute
        :raises:
            PymelLimbAttributeError: if attribute does not exist
        """
        return self.pymel_limb.get_attribute(attribute_name)

    @unlock_pymel_limb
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
        return add_attr(self.pymel_limb, attr_type, str(attribute_model),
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
