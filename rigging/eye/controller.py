import logging
import pprint
from smks_core.utils.maya import axes, decorators, joints, pymel_tools, xforms
from smks_core.rigging import name
from smks_core.rigging.eye import tools as eye_tools
from smks_core.rigging.eye.builders import base
from smks_core.rigging.eye.builders import cornea
from smks_core.rigging.eye.builders import eyeball
from smks_core.rigging.eye.builders import iris
from smks_core.rigging.eye.builders import pupil
from smks_core.rigging.eye.builders import specular


SPACE = ' ' * 4

# print 'eye.controller'


class EyeController(object):
    #       __   __   ___          __   __   __   __   ___  __  ___    ___  __
    # |\/| /  \ |  \ |__  |       |__) |__) /  \ |__) |__  |__)  |  | |__  /__`
    # |  | \__/ |__/ |___ |___    |    |  \ \__/ |    |___ |  \  |  | |___ .__/

    # Local properties
    center_item = eye_tools.mlocal_property('center_item', '')
    tip_item = eye_tools.mlocal_property('tip_item', '')

    side = eye_tools.mlocal_property('side', '')
    radius = eye_tools.mlocal_property('radius', '')
    primary_axis = eye_tools.mlocal_property('primary_axis', '')
    secondary_axis = eye_tools.mlocal_property('secondary_axis', '')
    msh_grp = eye_tools.mlocal_property('msh_grp', '')
    system_grp = eye_tools.mlocal_property('system_grp', '')
    root = eye_tools.mlocal_property('root', '')
    global_setup_grp = eye_tools.mlocal_property('global_setup_grp', '')

    build_surf_grp = eye_tools.mlocal_property('build_surf_grp', '')
    pupil_revolve_surf = eye_tools.mlocal_property('pupil_revolve_surf', '')
    iris_system_outer_loft_build_crv = eye_tools.mlocal_property(
        'iris_system_outer_loft_build_crv', '')
    eyeball_revolve_surf = eye_tools.mlocal_property(
        'eyeball_revolve_surf', '')
    eye_radius_attr = eye_tools.mlocal_property('eye_radius_attr', '')

    eye_loc = eye_tools.mlocal_property('eye_loc', '')
    anim_grp = eye_tools.mlocal_property('anim_grp', '')
    eye_skin = eye_tools.mlocal_property('eye_skin', '')
    ffd = eye_tools.mlocal_property('ffd', '')

    # base_system_msh = eye_tools.mlocal_property('base_system_msh', '')
    cornea_system_msh = eye_tools.mlocal_property('cornea_system_msh', '')
    eyeball_system_msh = eye_tools.mlocal_property('eyeball_system_msh', '')
    iris_system_msh = eye_tools.mlocal_property('iris_system_msh', '')
    pupil_system_msh = eye_tools.mlocal_property('pupil_system_msh', '')
    specular_system_msh = eye_tools.mlocal_property('specular_system_msh', '')
    type_data = eye_tools.mdistant_property('type_data')

    # Attributes
    eyeball_tip_attr = eye_tools.mlocal_property('eyeball_tip_attr', '')
    iris_inner_depth_attr = eye_tools.mlocal_property(
        'iris_inner_depth_attr', '')

    # Build Curves
    iris_outer_loft_build_crv = eye_tools.mlocal_property(
        'iris_outer_loft_build_crv', '')
    iris_inner_loft_build_crv = eye_tools.mlocal_property(
        'iris_inner_loft_build_crv', '')

    @property
    def val_data(self):
        return self.model.val_data

    @property
    def safe_val_data(self):
        return self.model.safe_val_data

    @property
    def type_data(self):
        return self.model.type_data

    @property
    def primary_axis_name(self):
        return axes.get_axis_from_vector(self.primary_axis)

    @property
    def system_mshs(self):
        """
        Return system meshes for every eye part of the eye
        (cornea, eyeball, iris, pupil)

        :return: all system meshes from eye parts
        :rtype: list
        """
        system_mshs = []
        for part in self.parts:
            if self.build.get(part):
                if part.system_msh:
                    system_mshs.append(part.system_msh)
        return system_mshs

    @property
    def edit_uv_duplicates(self):
        edit_uv_duplicates = []
        for part in self.parts:
            if self.build.get(part):
                if part.system_msh:
                    edit_uv_duplicates.append(part.system_msh)
        return edit_uv_duplicates

    def __init__(
            self, model, center_item, tip_item,
            side=None, naming_convention=None):
        super(EyeController, self).__init__()
        self.model = model
        logging.debug('side: {}'.format(side))
        self.side = side

        self.naming_convention = name.DEFAULT_NAMING_CONVENTION
        if naming_convention:
            logging.debug('naming_convention: {}'.format(naming_convention))
            if not name.check_convention(naming_convention):
                raise RuntimeError('Please provide a valid naming_convention')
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

        # Builders
        self.base = base.Base(self)
        self.cornea = cornea.Cornea(self)
        self.eyeball = eyeball.Eyeball(self)
        self.iris = iris.Iris(self)
        self.pupil = pupil.Pupil(self)
        self.specular = specular.Specular(self)

        self.parts = (
            self.base,
            self.cornea,
            self.eyeball,
            self.iris,
            self.pupil,
            self.specular,
            # self.eyelid,
        )

        self.build = {
            self.base: True,
            self.cornea: False,
            self.eyeball: True,
            self.iris: True,
            self.pupil: True,
            self.specular: True,
            # self.eyelid: True,
        }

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
        if self.side:
            raise RuntimeError("side has already been defined to: '{}'".format(
                self.side))
        if self.center_item and self.tip_item:
            logging.debug('self.naming_convention: {}'.format(
                self.naming_convention))
            center_side = self.naming_convention.get_side(self.center_item)
            tip_side = self.naming_convention.get_side(self.tip_item)
            if center_side != tip_side:
                raise RuntimeError(
                    'Center and tip items have different sides ("{}", "{}"").'
                    .format(center_side, tip_side))
            self.side = center_side
        else:
            self.side = None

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
            logging.debug("Getting primary axis from center and tip items...")
            logging.debug('{}self.center_item: {}'.format(
                SPACE, self.center_item))
            logging.debug('{}self.tip_item: {}'.format(
                SPACE, self.tip_item))
            self.primary_axis = joints.get_smart_main_axis(
                self.center_item, self.tip_item)
        else:
            logging.info(
                "No center and tip items provided: using default primary axis."
            )
            self.primary_axis = self.default_primary_axis
        logging.info('{}Primary Axis: {}'.format(SPACE * 2, self.primary_axis))

    def _set_secondary_axis(self):
        self.secondary_axis = (0, 1, 0)

    def _set_model(self, eye_loc):
        # logging.info('val_dict:')
        # pprint.pprint(val_dict)

        # logging.info('type_dict:')
        # pprint.pprint(type_dict)

        logging.info('Restoring model...')
        logging.info('self.model.__dict__ (before):')
        pprint.pprint(self.model.__dict__)

        logging.info('eye_loc: {}'.format(eye_loc))
        namespace = pymel_tools.get_namespace(eye_loc)
        logging.info('namespace: {}'.format(namespace))

        val_dict, type_dict = eye_tools.get_stored_model(eye_loc)
        # logging.info('val_dict:')
        # pprint.pprint(val_dict)
        # logging.info('type_dict:')
        # pprint.pprint(type_dict)

        for key, value in val_dict.iteritems():
            logging.info("{}- '{}': {} ({})".format(
                SPACE, key, value, type_dict.get(key)))
            typed_value = eye_tools.format_value(
                value, type_dict.get(key), ns=namespace)
            self.model.set_property(key, typed_value)

        logging.info('self.eye_loc: {}'.format(self.eye_loc))
        logging.info('self.model.__dict__ (after):')
        pprint.pprint(self.model.__dict__)

    def _set_properties(self):
        # Update Properties
        self._set_side()
        self._set_radius()
        self._set_primary_axis()
        self._set_secondary_axis()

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
        return self.colors.get(name)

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
        self._set_properties()
        for part in self.parts:
            if self.build.get(part):
                part.create_msh()
        self.base.store_model()

        logging.debug('center_item: {}'.format(self.center_item))
        if self.center_item:
            logging.debug('Placing eye_loc on Center Item...')
            self.base.place_eye_loc()
        self.base.select()
        # pprint.pprint(self.model.__dict__)

    @decorators.undoable
    def create_rig(self):
        """
        Run the entire eye setup procedure based on user queried features.
        """

        for eye_loc in eye_tools.get_selected_eye_locs():
            self._set_model(eye_loc)
            for part in self.parts:
                if self.build.get(part):
                    part.create_rig()
            for part in self.parts:
                if self.build.get(part):
                    part.add_ffd()
            logging.info('Done creating rig.')

    @decorators.undoable
    def edit_uvs(self):
        logging.info('system_mshs:')
        for _ in self.controller.system_mshs:
            logging.info('{}- {}'.format(SPACE, _))
        # self.edit_uv_duplicates = safe_duplicate.safe_duplicates(
        #     self.system_mshs)
        raise RuntimeError('Not fully implemented yet.')

    @decorators.undoable
    def update_uvs(self):
        raise RuntimeError('Not implemented yet.')

    # def show_view():
        # self.view = EyeView()
