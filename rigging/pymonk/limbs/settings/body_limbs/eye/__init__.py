from smks_core.rigging.pymonk.builders.rig_builders.herge_eye_rig_builder import \
    HergeEyeRigBuilder
from smks_core.rigging.pymonk.builders.rig_builders.skin_rig_builder import \
    SkinRigBuilder
from smks_core.rigging.pymonk.limbs.maya_limbs.pymel_limbs.pymel_limb_attributes import \
    AttributesEnum
from smks_core.rigging.pymonk.limbs.settings.side_limb_settings import (
    SideLimbSettings)

from smks_core.rigging.pymonk.builders.limb_initializers.eye_limb_initializer import EyeLimbInitializer

from smks_core.rigging.pymonk.builders.guide_builders.eye_guide_builder import (
    EyeGuideBuilder)

from smks_core.rigging.pymonk.builders.mod_builders.eye_mod_builder import (
    EyeModBuilder)

from smks_core.rigging.pymonk.builders.rig_builders.pre_rig_builder import (
    PreRigBuilder)
from smks_core.rigging.pymonk.builders.rig_builders.eye_rig_builder import (
    EyeRigBuilder)
from smks_core.rigging.pymonk.builders.rig_builders.post_rig_builder import (
    PostRigBuilder)


class Eye(SideLimbSettings):
    """
    Class that hold every default setting for an Eye limb.
    """

    def __init__(self, indent=0):
        super(Eye, self).__init__()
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
        self.colors = {'eyeball': [0.75, 0.75, 0.75],
                       'iris': [0, 0.34615, 0.5],
                       'pupil': [0, 0, 0],
                       'specular': [1, 1, 1],
                       'cornea': [0, 0, 0]}

        self._conditional_guide_builders = ((None, EyeGuideBuilder), )
        self._conditional_mod_builders = ((AttributesEnum.CARTOON_STYLE,
                                           EyeModBuilder),)

        self._conditional_rig_builders = (
            (None, PreRigBuilder),
            (AttributesEnum.CARTOON_STYLE, EyeRigBuilder),
            (AttributesEnum.HERGE_STYLE, HergeEyeRigBuilder),
            (AttributesEnum.HERGE_STYLE, SkinRigBuilder),
            (None, PostRigBuilder))

    def initialize(self, pymel_limb):
        EyeLimbInitializer(pymel_limb, self)
