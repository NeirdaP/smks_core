import logging
# import pprint
from smks_core.utils.maya import axes, decorators, display, joints, pymel_tools
from smks_core.utils.maya import selection, uis, xforms
from supa.lib.py_tools.qt.dialogs.eye_mod_dialog import EyeModDialog
from supa.lib.py_tools.qt.dialogs.eye_rig_dialog import EyeRigDialog
from smks_core.rigging import name
from smks_core.rigging.eye import exceptions, model
from smks_core.rigging.eye.tools import model_property, get_stored_model
from smks_core.rigging.eye.tools import format_value, get_selected_eye_locs
from smks_core.rigging.eye.builders import core
from smks_core.rigging.eye.builders import _abstract
from smks_core.rigging.eye.builders import cornea
from smks_core.rigging.eye.builders import eyeball
from smks_core.rigging.eye.builders import iris
from smks_core.rigging.eye.builders import pupil
from smks_core.rigging.eye.builders import specular


SPACE = ' ' * 4


class EyeController(object):
    #       __   __   ___          __   __   __   __   ___  __  ___    ___  __
    # |\/| /  \ |  \ |__  |       |__) |__) /  \ |__) |__  |__)  |  | |__  /__`
    # |  | \__/ |__/ |___ |___    |    |  \ \__/ |    |___ |  \  |  | |___ .__/

    # Local properties
    center_item = model_property('center_item', '')
    tip_item = model_property('tip_item', '')

    side = model_property('side', '')
    radius = model_property('radius', '')
    primary_axis = model_property('primary_axis', '')
    abs_primary_axis = model_property('abs_primary_axis', '')
    secondary_axis = model_property('secondary_axis', '')

    # Groups
    root = model_property('root', '')

    global_setup_grp = model_property('global_setup_grp', '')
    msh_grp = model_property('msh_grp', '')
    system_grp = model_property('system_grp', '')
    anim_grp = model_property('anim_grp', '')
    uv_msh_grp = model_property('uv_msh_grp', '')
    build_surf_grp = model_property('build_surf_grp', '')

    # Rigging nodes
    eye_loc = model_property('eye_loc', '')

    eye_skin = model_property('eye_skin', '')
    ffd = model_property('ffd', '')
    pupil_revolve_surf = model_property('pupil_revolve_surf', '')
    iris_system_outer_loft_build_crv = model_property(
        'iris_system_outer_loft_build_crv', '')
    eyeball_revolve_surf = model_property(
        'eyeball_revolve_surf', '')

    # Attributes
    # val_data_attr = model_property('val_data_attr', '')
    # type_data_attr = model_property('type_data_attr', '')
    eyeball_tip_attr = model_property('eyeball_tip_attr', '')
    eye_radius_attr = model_property('eye_radius_attr', '')
    iris_inner_depth_attr = model_property(
        'iris_inner_depth_attr', '')
    # Data
    # val_data = model_property('val_data')
    # safe_val_data = model_property('safe_val_data')
    # type_data = model_property('type_data')

    # Build Curves
    iris_outer_loft_build_crv = model_property(
        'iris_outer_loft_build_crv', '')
    iris_inner_loft_build_crv = model_property(
        'iris_inner_loft_build_crv', '')

    # Part specific meshes
    cornea_system_msh = model_property('cornea_system_msh', '')
    eyeball_system_msh = model_property('eyeball_system_msh', '')
    iris_system_msh = model_property('iris_system_msh', '')
    pupil_system_msh = model_property('pupil_system_msh', '')
    specular_system_msh = model_property('specular_system_msh', '')

    cornea_msh = model_property('cornea_msh', '')
    eyeball_msh = model_property('eyeball_msh', '')
    iris_msh = model_property('iris_msh', '')
    pupil_msh = model_property('pupil_msh', '')
    specular_msh = model_property('specular_msh', '')

    cornea_uv_msh = model_property('cornea_uv_msh', '')
    eyeball_uv_msh = model_property('eyeball_uv_msh', '')
    iris_uv_msh = model_property('iris_uv_msh', '')
    pupil_uv_msh = model_property('pupil_uv_msh', '')
    specular_uv_msh = model_property('specular_uv_msh', '')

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
    def abs_primary_axis_name(self):
        return axes.get_axis_from_vector(self.abs_primary_axis)

    @property
    def system_mshs(self):
        """
        Return system meshes for every eye part of the eye
        (cornea, eyeball, iris, pupil)

        :return: all system meshes from eye parts
        :rtype: list
        """
        return [part.system_msh for part in self.builders]

    @property
    def mshs(self):
        return [part.msh for part in self.builders]

    @property
    def uv_mshs(self):
        return [part.uv_msh for part in self.builders]

    @property
    def selected_eye_loc(self):
        return self._selected_eye_loc

    def __init__(self):
        super(EyeController, self).__init__()
        self.model = model.EyeModel()

        self._set_naming_convention(None)

        self.center_item = None
        self.tip_item = None
        self.side = None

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
        self.core = core.Core(self)
        self.cornea = cornea.Cornea(self)
        self.eyeball = eyeball.Eyeball(self)
        self.iris = iris.Iris(self)
        self.pupil = pupil.Pupil(self)
        self.specular = specular.Specular(self)

        self.parts = (
            self.core,
            self.cornea,
            self.eyeball,
            self.iris,
            self.pupil,
            self.specular,
            # self.eyelid,
        )

        self.build = {
            self.core: True,
            self.cornea: False,
            self.eyeball: True,
            self.iris: True,
            self.pupil: True,
            self.specular: True,
            # self.eyelid: True,
        }

        self.view = None
        self._selected_eye_loc = None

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

    @property
    def selected_eye_locs(self):
        selected_eye_locs = get_selected_eye_locs()
        if not selected_eye_locs:
            raise exceptions.EyeLocSelectionError(
                'Select at least one Eye Locator first.')
        return selected_eye_locs

    @property
    def buildable_parts(self):
        """
        buildable parts

        :return: every part than can be built including core
        :rtype: list
        """
        return [part for part in self.parts if self.build.get(part)]

    @property
    def builders(self):
        """
        builders

        :return: every part than can be built and inherits from
        _abstract_builder
        :rtype: list
        """
        return [part for part in self.buildable_parts if isinstance(
            part, _abstract.Builder)]

    #  __   __              ___  ___           ___ ___       __   __   __
    # |__) |__) | \  /  /\   |  |__      |\/| |__   |  |__| /  \ |  \ /__`
    # |    |  \ |  \/  /~~\  |  |___     |  | |___  |  |  | \__/ |__/ .__/
    def _set_naming_convention(self, naming_convention):
        if naming_convention:
            logging.debug('naming_convention: {}'.format(naming_convention))
            if not name.check_convention(naming_convention):
                raise RuntimeError('Please provide a valid naming_convention')
            self.naming_convention = naming_convention
            # self.model.naming_convention = naming_convention
        else:
            logging.info('Setting default naming convention...')
            self.naming_convention = name.DEFAULT_NAMING_CONVENTION
        self.model.naming_convention = self.naming_convention.name

    @staticmethod
    def _get_stored_model(eye_loc):
        stored_model = get_stored_model(eye_loc)
        return stored_model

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
            logging.debug(
                "No center and tip items provided: using default primary axis."
            )
            self.primary_axis = self.default_primary_axis
        logging.debug('{}Primary Axis: {}'.format(
            SPACE * 2, self.primary_axis))

        self.abs_primary_axis = [abs(_) for _ in self.primary_axis]
        logging.debug('{}abs_primary_axis: {}'.format(
            SPACE * 2, self.abs_primary_axis))

    def _set_secondary_axis(self):
        self.secondary_axis = [
            self.primary_axis[2], self.primary_axis[0], self.primary_axis[1]]

    def _print_model(self, stored_model):
        logging.debug('Printing stored model...')
        val_data, type_data = stored_model
        logging.debug('val_data:')
        # pprint.pprint(val_data)
        logging.debug('type_data:')
        # pprint.pprint(type_data)

    def _set_model(self, stored_model, namespace):
        logging.debug('Setting self.mode from stored_model...')

        logging.debug('self.model.__dict__ (before):')
        # pprint.pprint(self.model.__dict__)

        val_data, type_data = stored_model

        logging.debug('{}Setting {} val_data and {} type_data)...'.format(
            SPACE, len(val_data), len(type_data)))
        logging.debug('val_data:')
        # pprint.pprint(val_data)
        logging.debug('type_data:')
        # pprint.pprint(type_data)

        for key, value in val_data.iteritems():
            logging.debug("{}- '{}': {} ({})".format(
                SPACE, key, value, type_data.get(key)))
            _type = type_data.get(key)
            typed_value = format_value(value, _type, ns=namespace)
            self.model.set(key, typed_value)

        logging.debug('self.model.__dict__ (after):')
        # pprint.pprint(self.model.__dict__)

        for part in self.builders:
            for suffix in ('msh', 'uv_msh'):
                name = '{}_{}'.format(part.name, suffix)
                value = self.model.get(name)
                logging.debug('Setting attr {} to value {}'.format(
                    name, value))
                setattr(self, name, value)

    def _set_properties(self):
        # Update Properties
        self._set_side()
        self._set_radius()
        self._set_primary_axis()
        self._set_secondary_axis()

    #  __        __          __            ___ ___       __   __   __
    # |__) |  | |__) |    | /  `     |\/| |__   |  |__| /  \ |  \ /__`
    # |    \__/ |__) |___ | \__,     |  | |___  |  |  | \__/ |__/ .__/
    def create_mod_view(self):
        self.view = EyeModDialog(self)
        self.view.show()

    def create_rig_view(self):
        self.view = EyeRigDialog(self)
        self.view.show()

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

    def store_model(self):
        logging.debug(
            'Storing model ({} safe_val_data and {} type_data)...'.format(
                len(self.safe_val_data), len(self.type_data)))
        # logging.debug('{}self.val_data:'.format(SPACE))
        # pprint.pprint(self.val_data)
        logging.debug('{}self.safe_val_data:'.format(SPACE))
        # pprint.pprint(self.safe_val_data)

        logging.debug('{}self.type_data:'.format(SPACE))
        # pprint.pprint(self.type_data)

        self.core.store_model(self.safe_val_data, self.type_data)

    @decorators.undoable
    def create_msh(self):
        """
        Run the entire eye setup procedure based on user queried features.
        """
        self._set_properties()
        for part in self.buildable_parts:
            part.create_msh()
        self.store_model()

        logging.debug('center_item: {}'.format(self.center_item))
        if self.center_item:
            logging.debug('Placing eye_loc on Center Item...')
            self.core.place_eye_loc()
        self.core.select()
        # pprint.pprint(self.model.__dict__)

    @decorators.undoable
    def create_rig(self):
        """
        Run the entire eye setup procedure based on user queried features.
        """

        for eye_loc in self.selected_eye_locs:
            namespace = pymel_tools.get_namespace(eye_loc)
            logging.debug('namespace: {}'.format(namespace))

            stored_model = self._get_stored_model(eye_loc)
            self._print_model(stored_model)

            self._set_model(stored_model, namespace)
            for part in self.buildable_parts:
                part.create_rig()

            for part in self.buildable_parts:
                part.add_ffd()
            logging.debug('Done creating rig.')

    def _get_selected_eye_loc(self):
        if not self._selected_eye_loc:
            selected_eye_locs = self.selected_eye_locs
            if len(selected_eye_locs) > 1:
                logging.debug(
                    'More than one eye locator is currently selected. Using'
                    ' only the first one: {}'.format(selected_eye_locs[0]))
        return selected_eye_locs[0]

    def _set_selected_eye_loc(self, eye_loc):
        self._selected_eye_loc = eye_loc
        logging.debug('self._selected_eye_loc: {}'.format(
            self._selected_eye_loc))
        self.view.set_selected_eye_loc(self._selected_eye_loc)

    @decorators.undoable
    def edit_uvs(self):
        try:
            self._set_selected_eye_loc(self._get_selected_eye_loc())

            namespace = pymel_tools.get_namespace(self.selected_eye_loc)
            logging.info('namespace: {}'.format(namespace))

            stored_model = self._get_stored_model(self.selected_eye_loc)
            self._print_model(stored_model)

            self._set_model(stored_model, namespace)

            for part in self.buildable_parts:
                part.edit_uvs()
        except exceptions.EditUvStateError:
            raise exceptions.EditUvStateError(
                'Eye {} was already in Edit UVs mode'.format(
                    self.selected_eye_loc))
        except Exception:
            raise
        self.store_model()

        logging.debug('uv_mshs:')
        for _ in self.uv_mshs:
            logging.debug('{}- {}'.format(SPACE, _))
        display.focus(self.uv_mshs)
        uis.uv_editor()
        selection.select_items(self.uv_mshs)

    @decorators.undoable
    def update_uvs(self):
        """
        sampleSpace is set to component based by default
        transfer_uvs is set to single UV set by default
        delete history (after uv transfert) is set to True by default
        """
        namespace = pymel_tools.get_namespace(self.selected_eye_loc)
        logging.debug('namespace: {}'.format(namespace))

        stored_model = self._get_stored_model(self.selected_eye_loc)
        # self._print_model(stored_model)

        self._set_model(stored_model, namespace)

        logging.debug('uv_mshs:')
        for _ in self.uv_mshs:
            logging.debug('{}- {}'.format(SPACE, _))

        for part in self.buildable_parts:
            part.update_uvs()

        for part in self.buildable_parts:
            part.delete_uv_msh()

        display.focus(self.mshs)
        uis.uv_editor()
        selection.select_items(self.mshs)
        self._set_selected_eye_loc(None)
