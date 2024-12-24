from smks_core.maya.nodes.attributes.attribute_types import (SeparatorAttr,
                                                             DoubleAttr)
from smks_core.pymonk.limbs.settings.body_limbs import Eye
from smks_core.pymonk.maya.builders.limb_initializers.limb_initializer import (
    LimbInitializer)


class EyePupilLimbInit(LimbInitializer):
    _name = 'pupil'

    def __init__(self, limb, limb_settings: Eye):
        super().__init__(limb, limb_settings)
        self.default_pupil_radius = limb_settings.default_pupil_radius
        self.default_pupil_depth = limb_settings.default_pupil_depth
        self.default_pupil_width = limb_settings.default_pupil_width
        self.default_pupil_height = limb_settings.default_pupil_height

    def create_control_attributes(self):
        """
        Create pupil control attribute
        """
        self.limb.attribute.add(SeparatorAttr(f'{self._name}_controls'))
        shared_kwargs = {'min_value': 0.0, 'max_value': 10.0}
        settings = (('radius', self.default_pupil_radius),
                    ('depth', self.default_pupil_depth),
                    ('width', self.default_pupil_width),
                    ('height', self.default_pupil_height))
        for label, default_value in settings:
            # self.pymel_limb.add_attr('double', f'{self._name}_{label}',
            #                          dv=default_value, **shared_kwargs)
            model_attr = DoubleAttr(f'{self._name}_{label}', dv=default_value,
                                    **shared_kwargs)
            self.limb.attribute.add(model_attr)
