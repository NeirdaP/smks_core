# import logging
from smks_core.utils.python import math_tools
from smks_core.utils.maya import hierarchy, joints, xforms
from smks_core.rigging import naming_conventions as nc
from smks_core.rigging.eye.builders.base import *
from smks_core.rigging.eye.builders.cornea import *
from smks_core.rigging.eye.builders.eyeball import *
from smks_core.rigging.eye.builders.iris import *
from smks_core.rigging.eye.builders.pupil import *

SPACE = ' ' * 4


class EyeModel(object):
    def __init__(self):
        super(EyeModel, self).__init__()

        # Default Settings
        self.definition = 32
        self.default_eyeball_sections = 16
        self.default_eyeball_ratio = 0.97

        self.default_iris_radius = 7.0
        self.default_iris_depth = -5.0
        self.default_iris_width = 0.0
        self.default_iris_height = 0.0

        self.default_pupil_radius = 7.0
        self.default_pupil_depth = 10.0
        self.default_pupil_width = 0.0
        self.default_pupil_height = 0.0

        # Default Colors
        self.cornea_transparency = [0.9, 0.9, 0.9]
        self.eyeball_color = [0.9, 0.9, 0.9]
        self.iris_color = [0, 0.34615, 0.5]
        self.pupil_color = [0, 0, 0]

        # Shader Names
        self.naming_convention = nc.NamingConvention()
        self.eyeball_shader = 'eyeball_shader'
        self.iris_shader = 'iris_lambert'
        self.pupil_shader = 'pupil_lambert'

        self.side = None
        self.radius = None
        self.primary_axis = None
        self.secondary_axis = None

        # Global groups
        self.global_setup_grp = None
        self.global_anim_grp = None
        self.global_msh_grp = None

        # Eye groups
        self.system_grp = None
        self.anim_grp = None
        self.build_grp = None
        self.build_crv_grp = None
        self.revolve_build_crv_grp = None
        self.loft_build_crv_grp = None
        self.revolved_surf_grp = None
        self.lofted_surf_grp = None
        self.msh_grp = None

        # Attributes
        self.eye_radius_attr = None
        self.eyeball_aperture_attr = None
        self.eyeball_tip_attr = None
        self.aim_anim = None
        self.iris_depth_min_attr = None
        self.iris_depth_max_attr = None

        # Nodes
        # self.pupil_max_perimeter_curve_info = None
        self.eyeball_loft_build_crvs = None
        self.iris_end_loft_build_crv = None


class EyeController(object):
    def __init__(self, center_item, tip_item, naming_convention=None):
        super(EyeController, self).__init__()
        self.model = EyeModel()
        if naming_convention:
            self.model.naming_convention = naming_convention

        self.model.center_item = center_item
        self.model.tip_item = tip_item

        # Builders
        self.base = Base(self)
        self.cornea = Cornea(self)
        self.eyeball = Eyeball(self)
        self.iris = Iris(self)
        self.pupil = Pupil(self)

        self.view = None

    #       __   __   ___          __   __   __   __   ___  __  ___    ___  __
    # |\/| /  \ |  \ |__  |       |__) |__) /  \ |__) |__  |__)  |  | |__  /__`
    # |  | \__/ |__/ |___ |___    |    |  \ \__/ |    |___ |  \  |  | |___ .__/
    # Read Only
    @property
    def naming_convention(self):
        return self.model.naming_convention

    @property
    def center_item(self):
        return self.model.center_item

    @property
    def tip_item(self):
        return self.model.tip_item

    @property
    def definition(self):
        return self.model.definition

    @property
    def default_eyeball_ratio(self):
        return self.model.default_eyeball_ratio

    @property
    def default_eyeball_sections(self):
        return self.model.default_eyeball_sections

    @property
    def default_pupil_radius(self):
        return self.model.default_pupil_radius

    @property
    def default_pupil_depth(self):
        return self.model.default_pupil_depth

    @property
    def default_pupil_width(self):
        return self.model.default_pupil_width

    @property
    def default_pupil_height(self):
        return self.model.default_pupil_height

    @property
    def default_iris_depth(self):
        return self.model.default_iris_depth

    @property
    def eyeball_color(self):
        return self.model.eyeball_color

    @property
    def iris_color(self):
        return self.model.iris_color

    @property
    def pupil_color(self):
        return self.model.pupil_color

    @property
    def side(self):
        if not self.model.side:
            center_side = self.naming_convention.get_side(self.center_item)
            tip_side = self.naming_convention.get_side(self.tip_item)
            if center_side != tip_side:
                raise RuntimeError(
                    'Center and tip items have different sides ("{}", "{}"").'
                    .format(center_side, tip_side))
            self.model.side = center_side
        return self.model.side

    @property
    def eyeball_shader(self):
        return self.model.eyeball_shader

    @eyeball_shader.setter
    def eyeball_shader(self, eyeball_shader):
        self.model.eyeball_shader = eyeball_shader

    @property
    def iris_shader(self):
        return self.model.iris_shader

    @iris_shader.setter
    def iris_shader(self, iris_shader):
        self.model.iris_shader = iris_shader

    @property
    def pupil_shader(self):
        return self.model.pupil_shader

    @pupil_shader.setter
    def pupil_shader(self, pupil_shader):
        self.model.pupil_shader = pupil_shader

    @property
    def radius(self):
        """
        Return primary axis based on center and tip items' distance from each
        others.
        """
        if not self.model.radius:
            logging.debug(
                "Getting radius and axis from center and tip items...")
            self.model.radius = xforms.get_distance_between_items(
                self.center_item, self.tip_item)
        logging.debug(
            '{}self.model.radius: {}'.format(SPACE, self.model.radius))
        return self.model.radius

    @property
    def primary_axis(self):
        """Return primary axis based on center and tip items' orientation."""
        if not self.model.primary_axis:
            logging.info("Getting primary axis from center and tip items...")
            self.model.primary_axis = joints.get_smart_main_axis(
                self.model.center_item, self.tip_item)
        logging.info('{}self.model.primary_axis: {}'.format(
            SPACE, self.model.primary_axis))
        return self.model.primary_axis

    @property
    def secondary_axis(self):
        if not self.model.secondary_axis:
            self.model.secondary_axis = (0, 1, 0)
        logging.debug('{}self.model.secondary_axis: {}'.format(
            SPACE, self.model.secondary_axis))
        return self.model.secondary_axis

    @property
    def sign(self):
        """Return sign based on primary_axis' values."""
        if not self.nodel.sign:
            logging.debug("Getting sign from self.primary_axis...")
            self.model.sign = math_tools.get_sign(self.primary_axis)
        logging.debug('{}self.model.sign: {}'.format(SPACE, self.model.sign))
        return self.model.sign

    @property
    def eye_parent(self):
        """Return center_item's parent."""
        logging.debug("Getting center_item_parent...")
        self.model.eye_parent = hierarchy.get_parent(self.center_item)
        logging.debug('{}self.model.eye_parent: {}'.format(
            SPACE, self.model.eye_parent))
        return self.model.eye_parent

    @property
    def default_iris_radius(self):
        if not self.model.default_iris_radius:
            raise RuntimeError('No default_iris_radius has been defined yet.')
        return self.model.default_iris_radius

    @property
    def revolved_surf_grp(self):
        if not self.model.revolved_surf_grp:
            raise RuntimeError('No revolved_surf_grp has been defined yet.')
        return self.model.revolved_surf_grp

    @revolved_surf_grp.setter
    def revolved_surf_grp(self, revolved_surf_grp):
        self.model.revolved_surf_grp = revolved_surf_grp

    @property
    def msh_grp(self):
        if not self.model.msh_grp:
            raise RuntimeError('No msh_grp has been defined yet.')
        return self.model.msh_grp

    @msh_grp.setter
    def msh_grp(self, msh_grp):
        self.model.msh_grp = msh_grp

    @property
    def system_grp(self):
        if not self.model.system_grp:
            raise RuntimeError('No system_grp has been defined yet.')
        return self.model.system_grp

    @system_grp.setter
    def system_grp(self, system_grp):
        self.model.system_grp = system_grp

    @property
    def loft_build_crv_grp(self):
        if not self.model.loft_build_crv_grp:
            raise RuntimeError('No loft_build_crv_grp has been defined yet.')
        return self.model.loft_build_crv_grp

    @loft_build_crv_grp.setter
    def loft_build_crv_grp(self, loft_build_crv_grp):
        self.model.loft_build_crv_grp = loft_build_crv_grp

    @property
    def build_surf_grp(self):
        if not self.model.build_surf_grp:
            raise RuntimeError('No build_surf_grp has been defined yet.')
        return self.model.build_surf_grp

    @build_surf_grp.setter
    def build_surf_grp(self, build_surf_grp):
        self.model.build_surf_grp = build_surf_grp

    @property
    def lofted_surf_grp(self):
        if not self.model.lofted_surf_grp:
            raise RuntimeError('No lofted_surf_grp has been defined yet.')
        return self.model.lofted_surf_grp

    @lofted_surf_grp.setter
    def lofted_surf_grp(self, lofted_surf_grp):
        self.model.lofted_surf_grp = lofted_surf_grp

    @property
    def eye_radius_attr(self):
        if not self.model.eye_radius_attr:
            raise RuntimeError('No eye_radius_attr has been defined yet.')
        return self.model.eye_radius_attr

    @eye_radius_attr.setter
    def eye_radius_attr(self, eye_radius_attr):
        self.model.eye_radius_attr = eye_radius_attr

    @property
    def revolve_build_crv_grp(self):
        if not self.model.revolve_build_crv_grp:
            raise RuntimeError(
                'No revolve_build_crv_grp has been defined yet.')
        return self.model.revolve_build_crv_grp

    @revolve_build_crv_grp.setter
    def revolve_build_crv_grp(self, revolve_build_crv_grp):
        self.model.revolve_build_crv_grp = revolve_build_crv_grp

    @property
    def aim_anim(self):
        if not self.model.aim_anim:
            raise RuntimeError('No aim_anim has been defined yet.')
        return self.model.aim_anim

    @aim_anim.setter
    def aim_anim(self, aim_anim):
        self.model.aim_anim = aim_anim

    # @property
    # def pupil_max_perimeter_curve_info(self):
    #     if not self.model.pupil_max_perimeter_curve_info:
    #         raise RuntimeError(
    #             'No pupil_max_perimeter_curve_info has been defined yet.')
    #     return self.model.pupil_max_perimeter_curve_info

    # @pupil_max_perimeter_curve_info.setter
    # def pupil_max_perimeter_curve_info(self, pupil_max_perimeter_curve_info):
    #     self.model.pupil_max_perimeter_curve_info = \
    #         pupil_max_perimeter_curve_info

    @property
    def eyeball_loft_build_crvs(self):
        if not self.model.eyeball_loft_build_crvs:
            raise RuntimeError(
                'No eyeball_loft_build_crvs has been defined yet.')
        return self.model.eyeball_loft_build_crvs

    @eyeball_loft_build_crvs.setter
    def eyeball_loft_build_crvs(self, eyeball_loft_build_crvs):
        self.model.eyeball_loft_build_crvs = eyeball_loft_build_crvs

    @property
    def iris_end_loft_build_crv(self):
        if not self.model.iris_end_loft_build_crv:
            raise RuntimeError(
                'No iris_end_loft_build_crv has been defined yet.')
        return self.model.iris_end_loft_build_crv

    @iris_end_loft_build_crv.setter
    def iris_end_loft_build_crv(self, iris_end_loft_build_crv):
        self.model.iris_end_loft_build_crv = iris_end_loft_build_crv

    @property
    def eyeball_radius_attr(self):
        if not self.model.eyeball_radius_attr:
            raise RuntimeError(
                'No eyeball_radius_attr has been defined yet.')
        return self.model.eyeball_radius_attr

    @eyeball_radius_attr.setter
    def eyeball_radius_attr(self, eyeball_radius_attr):
        self.model.eyeball_radius_attr = eyeball_radius_attr

    @property
    def eyeball_tip_attr(self):
        if not self.model.eyeball_tip_attr:
            raise RuntimeError(
                'No eyeball_tip_attr has been defined yet.')
        return self.model.eyeball_tip_attr

    @eyeball_tip_attr.setter
    def eyeball_tip_attr(self, eyeball_tip_attr):
        self.model.eyeball_tip_attr = eyeball_tip_attr

    @property
    def eyeball_aperture_attr(self):
        if not self.model.eyeball_aperture_attr:
            raise RuntimeError(
                'No eyeball_aperture_attr has been defined yet.')
        return self.model.eyeball_aperture_attr

    @eyeball_aperture_attr.setter
    def eyeball_aperture_attr(self, eyeball_aperture_attr):
        self.model.eyeball_aperture_attr = eyeball_aperture_attr

    @property
    def iris_depth_min_attr(self):
        if not self.model.iris_depth_min_attr:
            raise RuntimeError(
                'No iris_depth_min_attr has been defined yet.')
        return self.model.iris_depth_min_attr

    @iris_depth_min_attr.setter
    def iris_depth_min_attr(self, iris_depth_min_attr):
        self.model.iris_depth_min_attr = iris_depth_min_attr

    @property
    def iris_depth_max_attr(self):
        if not self.model.iris_depth_max_attr:
            raise RuntimeError(
                'No iris_depth_max_attr has been defined yet.')
        return self.model.iris_depth_max_attr

    @iris_depth_max_attr.setter
    def iris_depth_max_attr(self, iris_depth_max_attr):
        self.model.iris_depth_max_attr = iris_depth_max_attr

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

    #  __        __          __            ___ ___       __   __   __
    # |__) |  | |__) |    | /  `     |\/| |__   |  |__| /  \ |  \ /__`
    # |    \__/ |__) |___ | \__,     |  | |___  |  |  | \__/ |__/ .__/
    def get_name(self, core_name, item_type, side=None):
        """
        Common method to get any new created item's name according to defined
        naming convention.
        """
        return self.naming_convention.get_name(core_name, item_type, side)

    def finish_iris_creation(self):
        """Callback that allows pupil class to trigger iris finish creation."""
        self.iris.finish_creation()

    def run(self):
        """
        Run the entire eye setup procedure based on user queried features.
        """
        settings = (
            [self.base, True],
            [self.cornea, False],
            [self.eyeball, True],
            [self.iris, True],
            [self.pupil, True],
            # [self.specular, True],
            # [self.eyelid, True],
        )
        for builder, state in settings:
            if state:
                builder.create()

    def show_view():
        self.view = EyeView()
