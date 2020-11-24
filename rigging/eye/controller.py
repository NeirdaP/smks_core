import logging
# import pprint
from smks_core.utils.maya import axes, decorators, joints, xforms
from smks_core.rigging import naming_conventions as nc
from smks_core.rigging.eye import tools as eye_tools
from smks_core.rigging.eye.builders import base
from smks_core.rigging.eye.builders import cornea
from smks_core.rigging.eye.builders import eyeball
from smks_core.rigging.eye.builders import iris
from smks_core.rigging.eye.builders import pupil
from smks_core.rigging.eye.builders import specular


SPACE = ' ' * 4

print 'eye.controller'


class EyeController(object):
    #       __   __   ___          __   __   __   __   ___  __  ___    ___  __
    # |\/| /  \ |  \ |__  |       |__) |__) /  \ |__) |__  |__)  |  | |__  /__`
    # |  | \__/ |__/ |___ |___    |    |  \ \__/ |    |___ |  \  |  | |___ .__/
    # Distant properties
    # default_eyeball_ratio = eye_tools.mdistant_property(
    #     'default_eyeball_ratio')
    # default_eyeball_sections = eye_tools.mdistant_property(
    #     'default_eyeball_sections')
    # eyeball_color = eye_tools.mdistant_property('eyeball_color')
    # default_iris_radius = eye_tools.mdistant_property('default_iris_radius')
    # default_iris_fade = eye_tools.mdistant_property('default_iris_fade')
    # default_iris_radius_offset = eye_tools.mdistant_property(
    #     'default_iris_radius_offset')
    # default_iris_inner_depth = eye_tools.mdistant_property(
    #     'default_iris_inner_depth')
    # default_iris_outer_depth = eye_tools.mdistant_property(
    #     'default_iris_outer_depth')
    # default_iris_width = eye_tools.mdistant_property('default_iris_width')
    # default_iris_height = eye_tools.mdistant_property('default_iris_height')
    # default_pupil_radius = eye_tools.mdistant_property('default_pupil_radius')
    # default_pupil_depth = eye_tools.mdistant_property('default_pupil_depth')
    # default_pupil_width = eye_tools.mdistant_property('default_pupil_width')
    # default_pupil_height = eye_tools.mdistant_property('default_pupil_height')
    # default_specular_radius = eye_tools.mdistant_property(
    #     'default_specular_radius')
    # default_specular_depth_ratio = eye_tools.mdistant_property(
    #     'default_specular_depth_ratio')
    # default_specular_voffset = eye_tools.mdistant_property(
    #     'default_specular_voffset')
    # default_specular_hoffset = eye_tools.mdistant_property(
    #     'default_specular_hoffset')
    # definition = eye_tools.mdistant_property('definition')

    # Local properties
    center_item = eye_tools.mlocal_property('center_item', '')
    tip_item = eye_tools.mlocal_property('tip_item', '')
    # naming_convention = eye_tools.mlocal_property('naming_convention', '')

    side = eye_tools.mlocal_property('side', '')
    radius = eye_tools.mlocal_property('radius', '')
    primary_axis = eye_tools.mlocal_property('primary_axis', '')
    secondary_axis = eye_tools.mlocal_property('secondary_axis', '')
    msh_grp = eye_tools.mlocal_property('msh_grp', '')
    system_grp = eye_tools.mlocal_property('system_grp', '')

    build_surf_grp = eye_tools.mlocal_property('build_surf_grp', '')
    pupil_revolve_surf = eye_tools.mlocal_property('pupil_revolve_surf', '')
    iris_system_outer_loft_build_crv = eye_tools.mlocal_property(
        'iris_system_outer_loft_build_crv', '')
    eyeball_revolve_surf = eye_tools.mlocal_property(
        'eyeball_revolve_surf', '')
    eye_radius_attr = eye_tools.mlocal_property('eye_radius_attr', '')

    @property
    def primary_axis_name(self):
        if not self.model.primary_axis_name:
            self.model.primary_axis_name = axes.get_axis_from_vector(
                self.primary_axis)
        return self.model.primary_axis_name

    # Attributes
    eyeball_tip_attr = eye_tools.mlocal_property('eyeball_tip_attr', '')
    iris_inner_depth_attr = eye_tools.mlocal_property(
        'iris_inner_depth_attr', '')

    # Build Curves
    iris_outer_loft_build_crv = eye_tools.mlocal_property(
        'iris_outer_loft_build_crv', '')
    iris_inner_loft_build_crv = eye_tools.mlocal_property(
        'iris_inner_loft_build_crv', '')

    def __init__(
            self, model, center_item, tip_item,
            side=None, naming_convention=None):
        super(EyeController, self).__init__()
        self.model = model
        logging.info('side: {}'.format(side))
        self.side = side

        self.naming_convention = nc.NamingConvention()
        if naming_convention:
            logging.info('naming_convention: {}'.format(naming_convention))
            # if type(naming_convention) is not nc.NamingConvention:
            #     raise RuntimeError('Please provide a valid naming_convention')
            self.naming_convention = naming_convention
            # self.model.naming_convention = naming_convention
        self.model.naming_convention = self.naming_convention.name

        self.center_item = center_item
        self.tip_item = tip_item

        # Default Settings
        self.default_primary_axis = (1, 0, 0)
        self.default_secondary_axis = (0, 1, 0)

        self.definition = 32
        self.default_eyeball_sections = 16
        self.default_eyeball_ratio = 0.97
        self.radius = 1.0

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
        self.cornea_transparency = [0.9, 0.9, 0.9]

        # Shader Colors
        self.colors = {
            'eyeball': [0.9, 0.9, 0.9],
            'iris': [0, 0.34615, 0.5],
            'pupil': [0, 0, 0],
            'specular': [1, 1, 1],
        }

        # Update Properties
        self._set_side()
        self._set_radius()
        self._set_primary_axis()
        self._set_secondary_axis()

        # Builders
        self.base = base.Base(self)
        self.cornea = cornea.Cornea(self)
        self.eyeball = eyeball.Eyeball(self)
        self.iris = iris.Iris(self)
        self.pupil = pupil.Pupil(self)
        self.specular = specular.Specular(self)

        self.view = None

    #         ___          __   __   __   __   ___  __  ___    ___  __
    # \  / | |__  |  |    |__) |__) /  \ |__) |__  |__)  |  | |__  /__`
    #  \/  | |___ |/\|    |    |  \ \__/ |    |___ |  \  |  | |___ .__/
    @property
    def create_cornea(self):
        return self.view.create_cornea
        # return self.create_cornea_check_box.isChecked()

    @property
    def create_eyeball(self):
        return self.view.create_eyeball
        # return self.create_eyeball_check_box.isChecked()

    @property
    def create_iris(self):
        return self.view.create_iris
        # return self.create_iris_check_box.isChecked()

    @property
    def create_pupil(self):
        return self.view.create_pupil
        # return self.create_pupil_check_box.isChecked()

    #  __   __              ___  ___           ___ ___       __   __   __
    # |__) |__) | \  /  /\   |  |__      |\/| |__   |  |__| /  \ |  \ /__`
    # |    |  \ |  \/  /~~\  |  |___     |  | |___  |  |  | \__/ |__/ .__/
    def _set_side(self):
        if not self.side:
            logging.info('self.naming_convention: {}'.format(
                self.naming_convention))
            center_side = self.naming_convention.get_side(self.center_item)
            tip_side = self.naming_convention.get_side(self.tip_item)
            if center_side != tip_side:
                raise RuntimeError(
                    'Center and tip items have different sides ("{}", "{}"").'
                    .format(center_side, tip_side))
            self.side = center_side

    def _set_radius(self):
        """
        set radius
        """
        if not self.radius:
            logging.debug(
                "Getting radius and axis from center and tip items...")
            self.radius = xforms.get_distance_between_items(
                self.center_item, self.tip_item)
        logging.debug('{}self.radius: {}'.format(SPACE, self.radius))

    def _set_primary_axis(self):
        """Return primary axis based on center and tip items' orientation."""
        if self.center_item and self.tip_item:
            logging.info("Getting primary axis from center and tip items...")
            logging.info('{}self.center_item: {}'.format(
                SPACE, self.center_item))
            logging.info('{}self.tip_item: {}'.format(
                SPACE, self.tip_item))
            self.primary_axis = joints.get_smart_main_axis(
                self.center_item, self.tip_item)
        else:
            logging.info(
                "No center and tip items provided: using default primary axis."
            )
        logging.info('{}Primary Axis: {}'.format(SPACE * 2, self.primary_axis))

    def _set_secondary_axis(self):
        self.secondary_axis = (0, 1, 0)

    def _set_model(self, dict):
        for key, value in dict.iteritems():
            self.model.setattr(key, value)

    #  __        __          __            ___ ___       __   __   __
    # |__) |  | |__) |    | /  `     |\/| |__   |  |__| /  \ |  \ /__`
    # |    \__/ |__) |___ | \__,     |  | |___  |  |  | \__/ |__/ .__/
    def get_name(self, core_name, item_type, side=None):
        """
        Common method to get any new created item's name according to defined
        naming convention.
        """
        return self.naming_convention.get_name(core_name, item_type, side)

    def get_color(self, name):
        return self.model.colors.get(name)

    def finish_eyeball_creation(self):
        """Callback that allows pupil class to trigger iris finish creation."""
        self.eyeball.finish_creation()

    def finish_iris_creation(self):
        """Callback that allows pupil class to trigger iris finish creation."""
        self.iris.finish_creation()

    @decorators.undoable
    def create_msh(self):
        """
        Run the entire eye setup procedure based on user queried features.
        """
        settings = (
            [self.base, True],
            [self.cornea, True],
            [self.eyeball, True],
            [self.iris, True],
            [self.pupil, True],
            [self.specular, True],
            # [self.eyelid, True],
        )
        for builder, state in settings:
            if state:
                builder.create_msh()
        # self.base.store_model(self.model.__dict__)

        logging.info('center_item: {}'.format(self.center_item))
        if self.center_item:
            logging.info('Placing eye_loc on Center Item...')
            self.base.place_eye_loc()
        self.base.select()
        # pprint.pprint(self.model.__dict__)

    def create_rig(self):
        """
        Run the entire eye setup procedure based on user queried features.
        """
        settings = (
            [self.base, True],
            [self.cornea, False],
            [self.eyeball, True],
            [self.iris, True],
            [self.pupil, True],
            [self.specular, True],
            # [self.eyelid, True],
        )
        for builder, state in settings:
            if state:
                builder.create_rig()

    # def show_view():
        # self.view = EyeView()
