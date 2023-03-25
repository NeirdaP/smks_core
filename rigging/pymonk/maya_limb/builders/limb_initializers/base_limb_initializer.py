from smks_core.logging import LOGGER, SPACE

from smks_core.rigging.pymonk.maya_limb.pymel_limb_attributes import \
    AttributesEnum
from smks_core.rigging.pymonk.maya_limb.pymel_limb_decorators import \
    unlock_pymel_limb


class BaseLimbInitializer(object):
    def __init__(self, pymel_limb, limb_settings, global_index):
        super(BaseLimbInitializer, self).__init__()

        self._pymel_limb = pymel_limb
        self._limb_settings = limb_settings

        self.set_naming_convention_name(limb_settings.naming_convention_name)
        # side
        # tmp_side = 'side'
        # LOGGER.info(f'limb_settings.side: {limb_settings.side}')
        # LOGGER.info(f'limb_settings.__dict__:')
        # for key, value in limb_settings.__dict__.items():
        #     LOGGER.info(f'{key}: {value}')
        # LOGGER.info(f'limb_settings.__dict__.get(\'side\'): '
        #             f'{limb_settings.__dict__.get(tmp_side)}')

        # if limb_settings.side is None:
        #     raise RuntimeError(f'Expected a side name, '
        #                        f'got {limb_settings.side}')
        self.set_color(limb_settings.color)
        self.set_limb_type(limb_settings.limb_type)
        self.set_draw_style(self.limb_draw_style)
        self.set_global_index(global_index)
        LOGGER.info(f'pymel_limb 1: {pymel_limb}')
        for attr_name in AttributesEnum.LIMB_SETTINGS:
            value = limb_settings.__dict__.get(attr_name)
            self.set_attribute(attr_name, value)
        LOGGER.info(f'pymel_limb 2: {pymel_limb}')
        pymel_limb.set_name()
        LOGGER.info(f'pymel_limb 3: {pymel_limb}')

    def set_naming_convention_name(self, naming_convention_name):
        self.pymel_limb.naming_convention_name.set(naming_convention_name)

    def set_side(self, side):
        LOGGER.debug(f'side: {side}')
        if side.lower() == 'explicit_center':
            side = 'Center'
        LOGGER.debug(f'side: {side}')
        self.pymel_limb.side.set(str(side).capitalize())

    def set_color(self, color):
        self.pymel_limb.color.set(color)

    def set_limb_type(self, limb_type):
        self.pymel_limb.set_maya_joint_type_label(limb_type)

    @property
    def limb_draw_style(self):
        return 1

    @property
    def pymel_limb(self):
        return self._pymel_limb

    @property
    def limb_settings(self):
        return self._limb_settings

    def set_draw_style(self, draw_style):
        self.pymel_limb.drawStyle.set(draw_style)

    @unlock_pymel_limb
    def set_attribute(self, attr_name, value):
        """
        Set self.pymel_limb's attribute with given attr_name to given value.
        :param attr_name: name of a PymelLimb attribute
        :type attr_name: str
        :param value: new value of the attribute
        :type value: Any (bool, int, list, tuple)
        """
        LOGGER.info(f'Setting {self}.{attr_name} to {value}...')
        if attr_name == AttributesEnum.SIDE:
            LOGGER.debug(f'Turning side {value} into...')
            value = value.capitalize()
            LOGGER.debug(f'{SPACE}{value}.')
        attr = self.pymel_limb.get_attribute(attr_name)
        LOGGER.debug(f'{SPACE}Setting attr {attr}\'s value: {value}.')
        attr.set(lock=False)
        attr.set(value, lock=True)
        LOGGER.debug(f'{SPACE}attr: {attr}.')
        LOGGER.debug(f'{SPACE}attr.get(): {attr.get()}.')

    def set_global_index(self, global_index):
        LOGGER.info(f'Setting global_index {global_index} to self.pymel_limb '
                    f'{self.pymel_limb}...')
        if global_index is None:
            raise ValueError(f'Expected a global_index of type int, got '
                             f'{global_index}')
        self.set_attribute(AttributesEnum.GLOBAL_INDEX, global_index)
