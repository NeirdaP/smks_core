from smks_core.logging import LOGGER

from smks_core.rigging.pymonk.maya_limb.builders.base.base_builder import \
    BaseBuilder
from smks_core.rigging.pymonk.maya_limb.pymel_limb_attributes import \
    AttributesEnum


class BaseLimbInitializer(object):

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
        self.pymel_limb._set_maya_joint_type_label(limb_type)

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

    def set_attribute(self, attr_name, value):
        attr = self.pymel_limb.get_attribute(attr_name)
        attr.set(lock=False)
        attr.set(value, lock=True)

    def set_global_index(self, global_index):
        if global_index is None:
            raise ValueError('Expected a global_index of type int, '
                             'got {}'.format(global_index))
        self.set_attribute(AttributesEnum.GLOBAL_INDEX, global_index)

    def __init__(self, pymel_limb, limb_settings, global_index):
        super(BaseLimbInitializer, self).__init__()

        self._pymel_limb = pymel_limb
        self._limb_settings = limb_settings

        self.set_naming_convention_name(limb_settings.naming_convention_name)
        # side
        self.set_side(limb_settings.side)
        self.set_color(limb_settings.color)
        self.set_limb_type(limb_settings.limb_type)
        self.set_draw_style(self.limb_draw_style)
        self.set_global_index(global_index)
        settings = (
            (AttributesEnum.INCREMENT, limb_settings.increment),
            (AttributesEnum.GRAPH_POSITION, limb_settings.graph_position),
            (AttributesEnum.GRAPH_OFFSET, limb_settings.graph_offset),
            (AttributesEnum.SEGMENTS, limb_settings.segments),
            (AttributesEnum.IK_FK, limb_settings.ik_fk),
            (AttributesEnum.ORIENT_SWITCH, limb_settings.orient_switch),
            (AttributesEnum.AIM_VECTOR, limb_settings.aim_vector),
            (AttributesEnum.UP_VECTOR, limb_settings.up_vector),
            (AttributesEnum.LENGTH, limb_settings.length),
            (AttributesEnum.DIRECTION, limb_settings.direction),
            (AttributesEnum.UP_DIRECTION, limb_settings.up_direction)
        )
        [self.set_attribute(attr_name, value) for attr_name, value in settings]
        # pymel_limb.set_locked_attribute(AttributesEnum.INCREMENT, i + 1)
        pymel_limb.set_name()
