from smks_core.rigging.pymonk.limb_settings.base_limbs.base_side_limb import \
    BaseSideLimb

from smks_core.rigging.pymonk.maya_limb.builders.limb_initializers\
    .eye_limb_initializer import EyeLimbInitializer

from smks_core.rigging.pymonk.maya_limb.builders.guide_builders\
    .eye_guide_builder import EyeGuideBuilder

from smks_core.rigging.pymonk.maya_limb.builders.mod_builders.eye_mod_builder \
    import EyeModBuilder

from smks_core.rigging.pymonk.maya_limb.builders.rig_builders.pre_rig_builder\
    import PreRigBuilder
from smks_core.rigging.pymonk.maya_limb.builders.rig_builders.eye_rig_builder \
    import EyeRigBuilder
from smks_core.rigging.pymonk.maya_limb.builders.rig_builders.post_rig_builder\
    import PostRigBuilder


class Eye(BaseSideLimb):
    """
    Wrapper Class that offers an easier interface api to control an eye
    PymelLimb
    """

    def __init__(self, indent=0):
        super(Eye, self).__init__()
        self._eye_loc = None
        self.graph_offset = [60, -60]
        self._controller = None

        self.direction = (0, 0, 1)
        self.up_direction = (0, 1, 0)

        self.default_primary_axis = (1, 0, 0)
        self.default_secondary_axis = (0, 1, 0)

        self.definition = 32
        self.default_eyeball_sections = 16
        self.default_eyeball_ratio = 0.97
        self.default_radius = 1.0

        self.default_iris_radius = 3.0
        self.default_iris_fade = 5
        self.default_iris_radius_offset = 1.0
        self.default_iris_inner_depth = -1.0
        self.default_iris_outer_depth = -1.0
        self.default_iris_width = 10.0
        self.default_iris_height = 10.0

        self.default_pupil_radius = 7.0
        self.default_pupil_depth = 10.0
        self.default_pupil_width = 10.0
        self.default_pupil_height = 10.0

        self.default_specular_radius = 3
        self.default_specular_depth_ratio = 9.8
        self.default_specular_voffset = 3.5
        self.default_specular_hoffset = 3.5

        # Default Colors
        self.cornea_transparency = [1, 1, 1]

        # Shader Colors
        self.colors = {
            'eyeball': [0.75, 0.75, 0.75],
            'iris': [0, 0.34615, 0.5],
            'pupil': [0, 0, 0],
            'specular': [1, 1, 1],
            'cornea': [0, 0, 0],
        }

    @property
    def conditional_rig_builders(self):
        return ((None, PreRigBuilder),
                (None, EyeRigBuilder),
                (None, PostRigBuilder))

    def initialize(self, pymel_limb, asset_name):
        EyeLimbInitializer(pymel_limb, self, asset_name)

    def get_guide_builder(self, pymel_limb):
        """
        :param pymel_limb:
        :type pymel_limb:
        :return: EyeGuideBuilder instance
        :rtype: GuideBuilder
        """
        return EyeGuideBuilder(pymel_limb, self)

    def get_mod_builders(self, pymel_limb):
        """
        :param pymel_limb:
        :type pymel_limb:
        :return:
        :rtype: tuple
        """
        return EyeModBuilder(pymel_limb, self),

