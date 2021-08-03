import logging
# import pprint
from smks_core.utils.maya import axes, decorators, display, joints, pymel_tools
from smks_core.utils.maya import selection, uis, xforms, uvs
from smks_core.rigging.eye.controllers._model_controller import ModelController
from smks_core.rigging.eye.controllers._view_controller import ViewController
from smks_core.rigging.eye import exceptions
from smks_core.rigging.eye.settings import DefaultSettings
from smks_core.rigging.eye.tools import get_selected_eye_locs
from smks_core.rigging.eye.builders import core
from smks_core.rigging.eye.builders import _abstract
from smks_core.rigging.eye.builders import cornea
from smks_core.rigging.eye.builders import eyeball
from smks_core.rigging.eye.builders import iris
from smks_core.rigging.eye.builders import pupil
from smks_core.rigging.eye.builders import specular
from smks_core.rigging.exceptions import NamingConventionTypeError
from smks_core.rigging import naming
from smks_core.rigging.naming_conventions._abstract_naming_convention import \
    NamingConvention



SPACE = ' ' * 4


class EyeController(ModelController, ViewController, DefaultSettings):
    @property
    def selected_naming_convention(self):
        convention = naming.DEFAULT_NAMING_CONVENTION
        check1 = isinstance(convention, NamingConvention)
        logging.debug('check1: {}'.format(check1))
        check2 = naming.check_convention(convention)
        logging.debug('check2: {}'.format(check2))
        return convention
        # return self.view.naming_convention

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

    @property
    def selected_eye_locs(self):
        selected_eye_locs = get_selected_eye_locs()
        if not selected_eye_locs and not self.selected_eye_loc:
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

    def __init__(self):
        super(EyeController, self).__init__()

        # self.naming_convention = None
        # self.center_item = None
        # self.tip_item = None
        # self.side = None
        # self.default = settings.Default()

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

        self._selected_eye_loc = None

    #  __   __              ___  ___           ___ ___       __   __   __
    # |__) |__) | \  /  /\   |  |__      |\/| |__   |  |__| /  \ |  \ /__`
    # |    |  \ |  \/  /~~\  |  |___     |  | |___  |  |  | \__/ |__/ .__/
    def _init_radius(self):
        """
        set radius
        """
        if self.center_item and self.tip_item:
            logging.debug(
                "Getting radius and axis from center and tip items...")
            self.radius = xforms.get_distance_between_items(
                self.center_item, self.tip_item)
        else:
            self.radius = self.default_radius
        logging.debug('{}self.radius: {}'.format(SPACE, self.radius))

    def _init_primary_axis(self):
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
            self.primary_axis = self.default_primary_axis
        logging.info('{}Primary Axis: {}'.format(
            SPACE * 2, self.primary_axis))

    def _init_abs_primary_axis(self):
        logging.info('primary_axis: {}'.format(self.primary_axis))
        self.abs_primary_axis = [abs(_) for _ in self.primary_axis]
        logging.info('{}abs_primary_axis: {}'.format(
            SPACE * 2, self.abs_primary_axis))

    def _init_secondary_axis(self):
        logging.info('primary_axis: {}'.format(self.primary_axis))
        self.secondary_axis = [
            self.primary_axis[2], self.primary_axis[0], self.primary_axis[1]]

    def _initialize(self):
        # self.set_naming_convention(self.naming_convention)
        print self.selected_naming_convention
        self.naming_convention = self.selected_naming_convention
        self.check_naming_convention()
        self.set_center(self.selected_center_item)
        self.set_tip(self.selected_tip_item)
        self.set_side(self.selected_side)
        self._init_primary_axis()
        self._init_abs_primary_axis()
        self._init_secondary_axis()
        self._init_radius()

    def _get_selected_eye_loc(self):
        selected_eye_locs = self.selected_eye_locs
        print('selected_eye_locs = ', selected_eye_locs)
        if selected_eye_locs:
            if len(selected_eye_locs) > 1:
                display.message(
                    'More than one eye locator is currently selected. Using'
                    ' only the first one ({})'.format(selected_eye_locs[0]))
            print('returning', selected_eye_locs[0])
            return self.selected_eye_locs[0]

        elif self.selected_eye_loc:
            print('returning', self.selected_eye_loc)
            return self.selected_eye_loc

    #  __        __          __            ___ ___       __   __   __
    # |__) |  | |__) |    | /  `     |\/| |__   |  |__| /  \ |  \ /__`
    # |    \__/ |__) |___ | \__,     |  | |___  |  |  | \__/ |__/ .__/
    # def set_naming_convention(self, naming_convention):
    #     if naming_convention:
    #         logging.info('naming_convention: {}'.format(naming_convention))
    #         logging.info('type: {}'.format(type(naming_convention)))
    #         try:
    #             naming.check_convention(naming_convention)
    #             self.naming_convention = naming_convention
    #         except NamingConventionTypeError:
    #             raise RuntimeError('Please provide a valid naming_convention')

    #         # self.model.naming_convention = naming_convention
    #     else:
    #         logging.info('Setting default naming convention...')
    #         self.naming_convention = naming.DEFAULT_NAMING_CONVENTION
    #     self.model.naming_convention = self.naming_convention.name

    def check_naming_convention(self, convention=None):
        if convention is None:
            convention = self.naming_convention
        logging.info('Checking convention {} (type: {})'.format(
            convention, type(convention)))
        naming.check_convention(convention)

    def set_center(self, center_item):
        self.center_item = center_item

    def set_tip(self, tip_item):
        self.tip_item = tip_item

    def set_side(self, side):
        # if self.side:
        #     raise RuntimeError("side has already been defined to: '{}'".format(
        #         self.side))
        if self.center_item and self.tip_item:
            logging.info("Using center and tip item's side by default...")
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

        if side and self.side is None:
            self.side = side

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
        self._initialize()
        for part in self.buildable_parts:
            part.create_msh()

        uvs.layout_uvs(
            part.system_msh.faces for part in self.buildable_parts
            if part.system_msh)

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
            self.check_naming_convention()
            for part in self.buildable_parts:
                part.create_rig()

            for part in self.buildable_parts:
                part.add_ffd()
            logging.debug('Done creating rig.')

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

        stored_model = self._get_stored_model(self.selected_eye_loc)

        self._set_model(stored_model, namespace)

        display.focus(self.mshs)
        uis.uv_editor()
        selection.select_items(self.mshs)
        #self._set_selected_eye_loc(self._get_selected_eye_loc())

    def print_stored_model(self):
        for eye_loc in self.selected_eye_locs:
            namespace = pymel_tools.get_namespace(eye_loc)
            logging.debug('namespace: {}'.format(namespace))

            stored_model = self._get_stored_model(eye_loc)
            self._print_model(stored_model)

    def set_stored_model(self):
        for eye_loc in self.selected_eye_locs:
            namespace = pymel_tools.get_namespace(eye_loc)
            logging.debug('namespace: {}'.format(namespace))

            stored_model = self._get_stored_model(eye_loc)
            self._set_model(stored_model, namespace)

    def print_current_model(self):
        self._print_model(self._get_current_model())
