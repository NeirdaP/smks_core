# import logging
import pprint
from smks_core.utils.python import math_tools
from smks_core.utils.maya import axes, hierarchy, joints, xforms
from smks_core.rigging.eye import tools as eye_tools
from smks_core.rigging.eye.model import *
from smks_core.rigging.eye.builders.base import *
from smks_core.rigging.eye.builders.cornea import *
from smks_core.rigging.eye.builders.eyeball import *
from smks_core.rigging.eye.builders.iris import *
from smks_core.rigging.eye.builders.pupil import *
from smks_core.rigging.eye.builders.specular import *

SPACE = ' ' * 4


class EyeController(object):
    msh_grp = eye_tools.model_property('msh_grp', 'Bob')
    side = eye_tools.model_property('side', '')
    radius = eye_tools.model_property('radius', '')
    # Attributes
    eyeball_tip_attr = eye_tools.model_property('eyeball_tip_attr', '')
    iris_depth_attr = eye_tools.model_property('iris_depth_attr', '')
    # Build Curves
    iris_outer_loft_build_crv = eye_tools.model_property(
        'iris_outer_loft_build_crv', '')
    iris_inner_loft_build_crv = eye_tools.model_property(
        'iris_inner_loft_build_crv', '')

    def __init__(self, center_item, tip_item, naming_convention=None):
        super(EyeController, self).__init__()
        self.model = EyeModel()
        if naming_convention:
            self.model.naming_convention = naming_convention

        self.model.center_item = center_item
        self.model.tip_item = tip_item

        # Update Properties
        self._set_side()

        # Builders
        self.base = Base(self)
        self.cornea = Cornea(self)
        self.eyeball = Eyeball(self)
        self.iris = Iris(self)
        self.pupil = Pupil(self)
        self.specular = Specular(self)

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
    def default_iris_width(self):
        return self.model.default_iris_width

    @property
    def default_iris_height(self):
        return self.model.default_iris_height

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
    def default_specular_radius(self):
        return self.model.default_specular_radius

    @property
    def default_specular_depth_ratio(self):
        return self.model.default_specular_depth_ratio

    @property
    def default_specular_voffset(self):
        return self.model.default_specular_voffset

    @property
    def default_specular_hoffset(self):
        return self.model.default_specular_hoffset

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
    def specular_color(self):
        return self.model.specular_color

    # @property
    # def side(self):
    #     if not self.model.side:
    #         center_side = self.naming_convention.get_side(self.center_item)
    #         tip_side = self.naming_convention.get_side(self.tip_item)
    #         if center_side != tip_side:
    #             raise RuntimeError(
    #                 'Center and tip items have different sides ("{}", "{}"").'
    #                 .format(center_side, tip_side))
    #         self.model.side = center_side
    #     return self.model.side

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
    def specular_shader(self):
        return self.model.specular_shader

    @specular_shader.setter
    def specular_shader(self, specular_shader):
        self.model.specular_shader = specular_shader

    # @property
    # def radius(self):
    #     """
    #     Return primary axis based on center and tip items' distance from each
    #     others.
    #     """
    #     if not self.model.radius:
    #         logging.debug(
    #             "Getting radius and axis from center and tip items...")
    #         self.model.radius = xforms.get_distance_between_items(
    #             self.center_item, self.tip_item)
    #     logging.debug(
    #         '{}self.model.radius: {}'.format(SPACE, self.model.radius))
    #     return self.model.radius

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
    def primary_axis_name(self):
        if not self.model.primary_axis_name:
            self.model.primary_axis_name = axes.get_axis_from_vector(
                self.primary_axis)
        return self.model.primary_axis_name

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

    # @property
    # def msh_grp(self):
    #     if not self.model.msh_grp:
    #         raise RuntimeError('No msh_grp has been defined yet.')
    #     return self.model.msh_grp

    # @msh_grp.setter
    # def msh_grp(self, msh_grp):
    #     self.model.msh_grp = msh_grp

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

    @property
    def eyeball_loft_build_crvs(self):
        if not self.model.eyeball_loft_build_crvs:
            raise RuntimeError(
                'No eyeball_loft_build_crvs has been defined yet.')
        return self.model.eyeball_loft_build_crvs

    @eyeball_loft_build_crvs.setter
    def eyeball_loft_build_crvs(self, eyeball_loft_build_crvs):
        self.model.eyeball_loft_build_crvs = eyeball_loft_build_crvs

    # @property
    # def iris_inner_loft_build_crv(self):
    #     if not self.model.iris_inner_loft_build_crv:
    #         raise RuntimeError(
    #             'No iris_inner_loft_build_crv has been defined yet.')
    #     return self.model.iris_inner_loft_build_crv

    # @iris_inner_loft_build_crv.setter
    # def iris_inner_loft_build_crv(self, iris_inner_loft_build_crv):
    #     self.model.iris_inner_loft_build_crv = iris_inner_loft_build_crv

    @property
    def eyeball_radius_attr(self):
        if not self.model.eyeball_radius_attr:
            raise RuntimeError(
                'No eyeball_radius_attr has been defined yet.')
        return self.model.eyeball_radius_attr

    @eyeball_radius_attr.setter
    def eyeball_radius_attr(self, eyeball_radius_attr):
        self.model.eyeball_radius_attr = eyeball_radius_attr

    # @property
    # def eyeball_tip_attr(self):
    #     if not self.model.eyeball_tip_attr:
    #         raise RuntimeError(
    #             'No eyeball_tip_attr has been defined yet.')
    #     return self.model.eyeball_tip_attr

    # @eyeball_tip_attr.setter
    # def eyeball_tip_attr(self, eyeball_tip_attr):
    #     self.model.eyeball_tip_attr = eyeball_tip_attr

    @property
    def eyeball_aperture_attr(self):
        if not self.model.eyeball_aperture_attr:
            raise RuntimeError(
                'No eyeball_aperture_attr has been defined yet.')
        return self.model.eyeball_aperture_attr

    @eyeball_aperture_attr.setter
    def eyeball_aperture_attr(self, eyeball_aperture_attr):
        self.model.eyeball_aperture_attr = eyeball_aperture_attr

    # @property
    # def iris_depth_min_attr(self):
    #     if not self.model.iris_depth_min_attr:
    #         raise RuntimeError(
    #             'No iris_depth_min_attr has been defined yet.')
    #     return self.model.iris_depth_min_attr

    # @iris_depth_min_attr.setter
    # def iris_depth_min_attr(self, iris_depth_min_attr):
    #     self.model.iris_depth_min_attr = iris_depth_min_attr

    # @property
    # def iris_depth_max_attr(self):
    #     if not self.model.iris_depth_max_attr:
    #         raise RuntimeError(
    #             'No iris_depth_max_attr has been defined yet.')
    #     return self.model.iris_depth_max_attr

    # @iris_depth_max_attr.setter
    # def iris_depth_max_attr(self, iris_depth_max_attr):
    #     self.model.iris_depth_max_attr = iris_depth_max_attr

    @property
    def pupil_radius_attr(self):
        if not self.model.pupil_radius_attr:
            raise RuntimeError(
                'No pupil_radius_attr has been defined yet.')
        return self.model.pupil_radius_attr

    @pupil_radius_attr.setter
    def pupil_radius_attr(self, pupil_radius_attr):
        self.model.pupil_radius_attr = pupil_radius_attr

    @property
    def eye_loc(self):
        if not self.model.eye_loc:
            raise RuntimeError(
                'No eye_loc has been defined yet.')
        return self.model.eye_loc

    @eye_loc.setter
    def eye_loc(self, eye_loc):
        self.model.eye_loc = eye_loc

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
            center_side = self.naming_convention.get_side(self.center_item)
            tip_side = self.naming_convention.get_side(self.tip_item)
            if center_side != tip_side:
                raise RuntimeError(
                    'Center and tip items have different sides ("{}", "{}"").'
                    .format(center_side, tip_side))
            self.side = center_side
        return self.side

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
        return self.radius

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

    def create_msh(self):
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
                builder.create_msh()
        self.base.select()
        pprint.pprint(self.model.__dict__)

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

    def show_view():
        self.view = EyeView()
