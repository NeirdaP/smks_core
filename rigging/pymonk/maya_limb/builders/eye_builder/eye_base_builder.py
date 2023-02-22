from smks_core.logging import LOGGER, Indent
from smks_core.rigging.pymonk.maya_limb.builders.rig_builder import RigBuilder


class EyeBaseBuilder(RigBuilder):
    def __init__(self, pymel_limb, limb_settings):
        super(EyeBaseBuilder, self).__init__(pymel_limb, limb_settings)

        LOGGER.info('Using {} as self.eye_loc...'.format(pymel_limb))

        self.radius = self.pymel_limb.radius.get()

        self.definition = limb_settings.definition
        self.default_eyeball_sections = limb_settings.default_eyeball_sections
        self.default_eyeball_ratio = limb_settings.default_eyeball_ratio
        self.default_radius = limb_settings.default_radius

        self.default_iris_radius = limb_settings.default_iris_radius
        self.default_iris_fade = limb_settings.default_iris_fade
        self.default_iris_radius_offset = \
            limb_settings.default_iris_radius_offset
        self.default_iris_inner_depth = limb_settings.default_iris_inner_depth
        self.default_iris_outer_depth = limb_settings.default_iris_outer_depth
        self.default_iris_width = limb_settings.default_iris_width
        self.default_iris_height = limb_settings.default_iris_height

        self.default_pupil_radius = limb_settings.default_pupil_radius
        self.default_pupil_depth = limb_settings.default_pupil_depth
        self.default_pupil_width = limb_settings.default_pupil_width
        self.default_pupil_height = limb_settings.default_pupil_height

        self.default_specular_radius = limb_settings.default_specular_radius
        self.default_specular_depth_ratio = \
            limb_settings.default_specular_depth_ratio
        self.default_specular_voffset = limb_settings.default_specular_voffset
        self.default_specular_hoffset = limb_settings.default_specular_hoffset

        # Default Colors
        self.cornea_transparency = limb_settings.cornea_transparency

        # Shader Colors
        self.colors = limb_settings.colors

        self.center_item = pymel_limb

        # self._current_eye_loc = None
        # self._initialize()

    def get_name(self, core_name, item_type, side=None, extra_part=''):
        """
        Common method to get any new created item's name according to defined
        naming convention.
        """
        return self.naming_convention.get_name(
            core_name, item_type, side=side, extra_part=extra_part)

    def get_color(self, name):
        return self.colors.get(name)

    def create(self):
        raise NotImplementedError('Please make sure to implement create method')

    def finish_eyeball_creation(self):
        """Callback that allows pupil class to trigger iris finish creation."""
        self.eyeball.finish_creation()

    def finish_iris_creation(self):
        """Callback that allows pupil class to trigger iris finish creation."""
        self.iris.finish_creation()