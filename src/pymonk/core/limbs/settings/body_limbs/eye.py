from smks_core.src.pymonk.core.maya.limbs.attributes.eye_limb_attributes\
    import EyeLimbAttribute
from smks_core.src.pymonk.core.limbs.settings.side_limb_settings import (
    SideLimbSettings)


class Eye(SideLimbSettings):
    """
    Class that hold every default setting for an Eye limb.
    """

    def __init__(self):
        super().__init__()
        self._eye_loc = None
        self.graph_offset = [2, 0]
        self._controller = None
        self.auto_follow = False

        self.direction = (0, 0, 1)
        self.up_direction = (0, 1, 0)

        self.default_primary_axis = (1, 0, 0)
        self.default_secondary_axis = (0, 1, 0)

        self.definition = 32
        self.default_eyeball_sections = 16
        # self.default_eyeball_ratio = 0.97
        self.default_radius = 1.0

        # self.default_iris_radius = 3.0  # Moved to EyeLimbAttributes
        # self.default_iris_fade = 5  # Moved to EyeLimbAttributes
        # self.default_iris_radius_offset = 1.0   # Moved to EyeLimbAttributes
        # self.default_iris_inner_depth = -1.0   # Moved to EyeLimbAttributes
        # self.default_iris_outer_depth = -1.0
        # self.default_iris_width = 10.0
        # self.default_iris_height = 10.0

        # self.default_pupil_radius = 7.0
        # self.default_pupil_depth = 10.0
        # self.default_pupil_width = 10.0
        # self.default_pupil_height = 10.0

        # self.default_specular_radius = 3
        # self.default_specular_depth_ratio = 9.8
        # self.default_specular_voffset = 3.5
        # self.default_specular_hoffset = 3.5

        # Default Colors
        self.cornea_transparency = [1, 1, 1]

        # Shader Colors
        self.colors = {'eyeball': [0.75, 0.75, 0.75],
                       'iris': [0, 0.34615, 0.5],
                       'pupil': [0, 0, 0],
                       'specular': [1, 1, 1],
                       'cornea': [0, 0, 0]}

    @property
    def conditional_guide_builders(self) -> list:
        return [(True, 'EyeGuideBuilder'), ]

    @property
    def conditional_post_guide_builders(self) -> list:
        return [(True, 'PostGuideBuilder'), ]

    @property
    def conditional_mod_builders(self) -> list:
        return [
            (EyeLimbAttribute.CARTOON_STYLE, 'EyeModBuilder'),
            (EyeLimbAttribute.CARTOON_STYLE, 'CorneaModBuilder'),
            (EyeLimbAttribute.CARTOON_STYLE, 'EyeballModBuilder'),
            (EyeLimbAttribute.CARTOON_STYLE, 'IrisModBuilder'),
            (EyeLimbAttribute.CARTOON_STYLE, 'PupilModBuilder'),
            (EyeLimbAttribute.CARTOON_STYLE, 'IrisFinishModBuilder'),
            (EyeLimbAttribute.CARTOON_STYLE, 'EyeballFinishModBuilder'),
            (EyeLimbAttribute.CARTOON_STYLE, 'SpecularModBuilder'),
        ]

    @property
    def conditional_rig_builders(self) -> list:
        return [
            (True, 'PreRigBuilder'),
            (EyeLimbAttribute.CARTOON_STYLE, 'EyeFkRigBuilder'),
            (EyeLimbAttribute.CARTOON_STYLE, 'EyeIkRigBuilder'),
            (EyeLimbAttribute.CARTOON_STYLE, 'EyeSkinRigBuilder'),
            (EyeLimbAttribute.CARTOON_STYLE, 'CorneaRigBuilder'),
            (EyeLimbAttribute.CARTOON_STYLE, 'EyeballRigBuilder'),
            (EyeLimbAttribute.CARTOON_STYLE, 'IrisRigBuilder'),
            (EyeLimbAttribute.CARTOON_STYLE, 'PupilRigBuilder'),
            (EyeLimbAttribute.CARTOON_STYLE, 'SpecularRigBuilder'),

            (EyeLimbAttribute.HERGE_STYLE, 'HergeEyeRigBuilder'),
            (EyeLimbAttribute.HERGE_STYLE, 'SkinRigBuilder'),
            (True, 'PostRigBuilder')]

    @property
    def conditional_post_rig_builders(self) -> list:
        return [
            (EyeLimbAttribute.CARTOON_STYLE, 'EyePostRigBuilder'),
        ]