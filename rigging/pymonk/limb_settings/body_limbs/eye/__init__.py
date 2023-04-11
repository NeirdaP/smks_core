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
        return (
            (None, PreRigBuilder),
            (None, EyeRigBuilder),
            (None, PostRigBuilder),
        )

    def initialize(self, pymel_limb, asset_name):
        EyeLimbInitializer(pymel_limb, self, asset_name)

    def get_guide_builder(self, pymel_limb):
        return EyeGuideBuilder(pymel_limb, self)

    def get_mod_builders(self, pymel_limb):
        """
        :param pymel_limb:
        :type pymel_limb:
        :return:
        :rtype: tuple
        """
        return EyeModBuilder(pymel_limb, self),

    # @property
    # def controller(self):
    #     return self._controller

    # def set_controller(self, controller):
    #     self._controller = controller
    #     # Use the values set in the controller to initialize the Eye Limb
    #     self.radius = controller.radius
    #     self.side = controller.ui_side
    #     self.primary_axis = controller.primary_axis
    #     self.secondary_axis = controller.secondary_axis
    #     self.naming_convention = controller.ui_naming_convention
    #     self.center_item = controller.center_item
    #     self.definition = controller.definition
    #
    #     ind = Indent(indent)
    #     LOGGER.info('{}Creating new eye_loc...'.format(ind.nt()))
    #     LOGGER.info('{}self.naming_convention_name {}'.format(
    #         ind.nt(1), self.naming_convention_name))
    #     LOGGER.info('{}self.naming_convention {}'.format(
    #         ind.nt(1), self.naming_convention))
    #
    #     self._create_eye_loc()
    #
    #     LOGGER.debug('{}Created new self.eye_loc: {}'.format(
    #         ind.nt(1), self.eye_loc))
    #
    #     self._init_limb()
    #
    # def _create_eye_loc(self):
    #     """
    #     Create a new model_loc instance being the eye_loc
    #     eye_loc will hold every important node to remind in a couple of
    #     serialized dicts stored as Maya custom string attributes on the
    #     locator's transform
    #     :return: None
    #     """
    #     eye_loc_name = self.controller.get_eye_loc_name()
    #     LOGGER.debug('eye_loc_name: {}'.format(eye_loc_name))
    #
    #     # self.eye_loc = model_loc.create_new_model_loc(eye_loc_name)
    #     # self.eye_loc = get_limb_loc(eye_loc_name)
    #
    #     add_attr(self.eye_loc, 'short3', ln='primary_axis', dv=(0, 1, 0))
    #     add_attr(self.eye_loc, 'short3', ln='abs_primary_axis', dv=(0, 1, 0))
    #     add_attr(self.eye_loc, 'short3', ln='secondary_axis', dv=(0, 0, 1))
    #     # add_attr(self.eye_loc, 'short3', ln='radius', dv=(0, 0, 1))
    #
    #     LOGGER.debug('{}Created new self.eye_loc: {}'.format(
    #         SPACE, self.eye_loc))
    #     self.radius = self.controller.radius
    #     self.side = self.controller.ui_side
    #     self.primary_axis = self.controller.primary_axis
    #     self.secondary_axis = self.controller.secondary_axis
    #     self.naming_convention = self.controller.ui_naming_convention
    #     self.center_item = self.controller.center_item
    #     self.definition = self.controller.definition
    #
    #     self._eye_loc = function_that_creates_eye_loc(self)
    #
    # @property
    # def eye_loc(self):
    #     return self._eye_loc
    #
    # def create_node(self):
    #     new_node = function_that_creates_node()
    #     function_that_connects_new_node_to_eye_loc(new_node, self.eye_loc)
    #
    # def create_geometries(self):
    #     pass
    #
    # def create_rig(self):
    #     pass

