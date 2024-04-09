from smks_core.logging import LOGGER

from smks_core.maya.rigging.pymonk.limbs.settings.side_limb_settings import \
    SideLimbSettings
from smks_core.maya.rigging.pymonk.limbs.settings.body_limbs import BODY_LIMB_TYPES\
    as _BODY_LIMB_TYPES
from smks_core.maya.rigging.pymonk.limbs.settings.facial_limbs import \
    FACIAL_LIMB_TYPES as _FACIAL_LIMB_TYPES
from smks_core.maya.rigging.pymonk.limbs.settings.custom_limb import Custom
from smks_core.maya.rigging.pymonk.limbs.settings.pycoeur_limb import Pycoeur


class LimbSettingsManager(object):
    def __init__(self):
        super().__init__()

    BODY_LIMB_TYPES = tuple([_ for _ in _BODY_LIMB_TYPES])
    FACIAL_LIMB_TYPES = tuple([_ for _ in _FACIAL_LIMB_TYPES])

    # Limbs involved in every type of Rigging
    LIMB_TYPES = BODY_LIMB_TYPES + FACIAL_LIMB_TYPES + (Custom, Pycoeur)

    # String representation of all limb types
    LIMB_TYPE_NAMES = []

    # Dict of Singletons for every limbs type name
    LIMB_CLASSES = {}
    for _limb_type in LIMB_TYPES:
        try:
            limb_type_name = _limb_type().limb_type
        except TypeError as e:
            limb_type_name = _limb_type(custom_limb_type='custom').limb_type
        LIMB_TYPE_NAMES.append(limb_type_name)
        LIMB_CLASSES[limb_type_name] = _limb_type

    @classmethod
    def get_types(cls):
        return cls.LIMB_TYPES

    @classmethod
    def get_names(cls):
        return cls.LIMB_TYPE_NAMES

    @classmethod
    def classes_dict(cls):
        return cls.LIMB_CLASSES

    @classmethod
    def get_from_name(cls, limb_type):
        report = f'got: {limb_type} (type: {type(limb_type)}).'
        assert isinstance(limb_type, str), f'Expected a limb_type, {report}'
        assert isinstance(limb_type, str), (f'Expected a limb_Type of type '
                                            f'str, {report}')
        limb_class = cls.LIMB_CLASSES.get(limb_type, Custom)
        try:
            return limb_class()
        except TypeError as e:
            LOGGER.debug(str(e))
            return Custom(limb_type)

    @classmethod
    def get_from_index(cls, index):
        print('Returning Settings at index: {}...'.format(index))
        for i, _type in enumerate(cls.LIMB_TYPES):
            print('{} {}...'.format(i, _type))
        return cls.LIMB_TYPES[index]

    @classmethod
    def get_name_from_index(cls, index):
        print('Returning Setting name at index: {}...'.format(index))
        for i, _type in enumerate(cls.LIMB_TYPES):
            print('{} {}...'.format(i, _type))
        return cls.LIMB_TYPE_NAMES[index]

    @classmethod
    def get_from_pymel_limb(cls, pymel_limb):
        """
        :param pymel_limb: instance of PymelLimb
        :type pymel_limb: PymelLimb
        :return: BaseLimb instance, based on given PymelLimb's limbs type
        :rtype: BaseLimb
        """
        return cls.get_from_name(pymel_limb.otherType.get())

    @classmethod
    def is_centered(cls, limb_type):
        limb_class = cls.get_from_name(limb_type)
        limb_instance = limb_class

        if not isinstance(limb_instance, SideLimbSettings):
            print('limbs type {} is centered by default.'.format(limb_type))
            return True
