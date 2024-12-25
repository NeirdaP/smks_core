from smks_core.pymonk.maya.limb_attributes import LimbAttribute
from smks_core.pymonk.limbs.settings.side_limb_settings import SideLimbSettings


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

        self._conditional_guide_builders = [(True, 'EyeGuideBuilder'), ]
        self._conditional_mod_builders = [
            (LimbAttribute.CARTOON_STYLE, 'EyeModBuilder'),
            (LimbAttribute.CARTOON_STYLE, 'EyeCorneaModBuilder'),
            (LimbAttribute.CARTOON_STYLE, 'EyeEyeballModBuilder'),
            (LimbAttribute.CARTOON_STYLE, 'EyeIrisModBuilder'),
            (LimbAttribute.CARTOON_STYLE, 'EyePupilModBuilder'),
            (LimbAttribute.CARTOON_STYLE, 'EyeIrisFinishModBuilder'),
            (LimbAttribute.CARTOON_STYLE, 'EyeEyeballFinishModBuilder'),
            (LimbAttribute.CARTOON_STYLE, 'EyeSpecularModBuilder'),
        ]

        self._conditional_rig_builders = [
            (True, 'PreRigBuilder'),
            (LimbAttribute.CARTOON_STYLE, 'EyeRigBuilder'),
            (LimbAttribute.CARTOON_STYLE, 'EyeCoreRigBuilder'),
            (LimbAttribute.CARTOON_STYLE, 'EyeCorneaRigBuilder'),
            (LimbAttribute.CARTOON_STYLE, 'EyeEyeballRigBuilder'),
            (LimbAttribute.CARTOON_STYLE, 'EyeIrisRigBuilder'),
            (LimbAttribute.CARTOON_STYLE, 'EyePupilRigBuilder'),
            (LimbAttribute.CARTOON_STYLE, 'EyeSpecularRigBuilder'),

            (LimbAttribute.HERGE_STYLE, 'HergeEyeRigBuilder'),
            (LimbAttribute.HERGE_STYLE, 'SkinRigBuilder'),
            (True, 'PostRigBuilder')]

        self._conditional_post_rig_builders = []
