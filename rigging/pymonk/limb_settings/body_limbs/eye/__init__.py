from ...base_limb import SideLimb
from .settings import DefaultSettings
from smks_core.rigging.pymonk.maya_limb.builders.eye_builder.eye_rig_builder import \
    EyeRigBuilder


class Eye(SideLimb):
    """
    Wrapper Class that offers an easier interface api to control an eye
    PymelLimb
    """

    def __init__(self, indent=0):
        super(Eye, self).__init__()
        self._eye_loc = None
        self.graph_offset = [60, -60]
        self._controller = None

    # def get_rig_builder(self, pymel_limb):
    #     return EyeRigBuilder(pymel_limb, self)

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

