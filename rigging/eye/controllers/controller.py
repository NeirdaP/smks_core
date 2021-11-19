# import pprint
from smks_core.utils.maya import axes
from smks_core.utils.maya import decorators
from smks_core.utils.maya import display
from smks_core.utils.maya import joints
from smks_core.utils.maya import selection
from smks_core.utils.maya import uis
from smks_core.utils.maya import xforms
from smks_core.utils.maya import uvs
from smks_core.rigging import naming
from smks_core.utils.python import logging_tools
from smks_core.rigging.naming_conventions._abstract_naming_convention import \
    NamingConvention
from smks_core.rigging.eye import exceptions
from smks_core.rigging.eye.tools import get_selected_eye_locs
from smks_core.rigging.eye.settings import DefaultSettings
from smks_core.rigging.eye.builders import core
from smks_core.rigging.eye.builders import _abstract
from smks_core.rigging.eye.builders import cornea
from smks_core.rigging.eye.builders import eyeball
from smks_core.rigging.eye.builders import iris
from smks_core.rigging.eye.builders import pupil
from smks_core.rigging.eye.builders import specular
from smks_core.rigging.eye.controllers._view_controller import ViewController
from smks_core.rigging.eye.controllers._model_controller import ModelController


SPACE = ' ' * 4
LOGGER = logging_tools.get_smks_core_logger()


class EyeController(ModelController, ViewController, DefaultSettings):
    #  __   __   __   __   ___  __  ___    ___  __
    # |__) |__) /  \ |__) |__  |__)  |  | |__  /__`
    # |    |  \ \__/ |    |___ |  \  |  | |___ .__/
    @property
    def selected_naming_convention(self):
        convention = naming.DEFAULT_NAMING_CONVENTION
        check1 = isinstance(convention, NamingConvention)
        LOGGER.debug('check1: {}'.format(check1))
        check2 = naming.check_convention(convention)
        LOGGER.debug('check2: {}'.format(check2))
        return convention
        # return self.view.naming_convention

    @property
    def naming_convention(self):
        """
        Special property that is required during eye_loc creation
        """
        if self.eye_loc:
            if self._naming_convention:
                return self._naming_convention
        return self.selected_naming_convention

    @property
    def side(self):
        """
        Special property that is required during eye_loc creation
        """
        return self._side if self.eye_loc else self.selected_side

    @property
    def primary_axis_name(self):
        return axes.get_axis_from_vector(self.primary_axis)

    @property
    def abs_primary_axis_name(self):
        return axes.get_axis_from_vector(self.abs_primary_axis)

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

    @property
    def system_mshs(self):
        """
        Return system meshes for every buildable part of the eye
        (cornea, eyeball, iris, pupil)

        :return: all system meshes from eye parts
        :rtype: list
        """
        return [part.system_msh for part in self.builders]

    @property
    def mshs(self):
        """
        Return meshes for every buildable part of the eye
        (cornea, eyeball, iris, pupil)

        :return: all system meshes from eye parts
        :rtype: list
        """
        return [part.msh for part in self.builders]

    @property
    def uv_mshs(self):
        """
        Return meshes for every buildable part of the eye
        (cornea, eyeball, iris, pupil)

        :return: all system meshes from eye parts
        :rtype: list
        """
        return [part.uv_msh for part in self.builders]

    @property
    def selected_eye_locs(self):
        selected_eye_locs = get_selected_eye_locs()
        if not selected_eye_locs and not self.current_eye_loc:
            raise exceptions.EyeLocSelectionError(
                'Select at least one Eye Locator first.')
        return selected_eye_locs

    def __init__(self):
        super(EyeController, self).__init__()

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

        self._current_eye_loc = None
        self._initialize()

    #  __   __              ___  ___           ___ ___       __   __   __
    # |__) |__) | \  /  /\   |  |__      |\/| |__   |  |__| /  \ |  \ /__`
    # |    |  \ |  \/  /~~\  |  |___     |  | |___  |  |  | \__/ |__/ .__/
    def _init_radius(self):
        """
        set radius
        """
        if self.center_item and self.tip_item:
            LOGGER.debug(
                "Getting radius and axis from center and tip items...")
            self.radius = xforms.get_distance_between_items(
                self.center_item, self.tip_item)
        else:
            self.radius = self.default_radius
        LOGGER.debug('{}self.radius: {}'.format(SPACE, self.radius))

    def _init_primary_axis(self):
        """Return primary axis based on center and tip items' orientation."""
        if self.center_item and self.tip_item:
            LOGGER.info("Getting primary axis from center and tip items...")
            LOGGER.info('{}self.center_item: {}'.format(
                SPACE, self.center_item))
            LOGGER.info('{}self.tip_item: {}'.format(
                SPACE, self.tip_item))
            self.primary_axis = joints.get_smart_main_axis(
                self.center_item, self.tip_item)
        else:
            LOGGER.info(
                "No center and tip items provided: using default primary axis."
            )
            self.primary_axis = self.default_primary_axis
        LOGGER.info('{}Primary Axis: {}'.format(
            SPACE * 2, self.primary_axis))

    def _init_abs_primary_axis(self):
        LOGGER.info('primary_axis: {}'.format(self.primary_axis))
        self.abs_primary_axis = [abs(_) for _ in self.primary_axis]
        LOGGER.info('{}abs_primary_axis: {}'.format(
            SPACE * 2, self.abs_primary_axis))

    def _init_secondary_axis(self):
        LOGGER.info('primary_axis: {}'.format(self.primary_axis))
        self.secondary_axis = [
            self.primary_axis[2], self.primary_axis[0], self.primary_axis[1]]

    def _initialize(self):
        # # self.set_naming_convention(self.naming_convention)
        # print self.selected_naming_convention
        LOGGER.info('self.selected_naming_convention: {}'.format(
            self.selected_naming_convention))
        if not self.eye_loc:
            LOGGER.warning('No self.eye_loc yet.')
            return
        LOGGER.info('self.naming_convention (before): {}'.format(
            self.naming_convention))
        self.naming_convention = self.selected_naming_convention
        LOGGER.info('self.naming_convention (after): {}'.format(
            self.naming_convention))
        # self.check_naming_convention()
        # self.set_center(self.selected_center_item)
        # self.set_tip(self.selected_tip_item)
        # self.set_side(self.selected_side)
        # self._init_primary_axis()
        # self._init_abs_primary_axis()
        # self._init_secondary_axis()
        # self._init_radius()

    # @property
    # def current_eye_loc(self):
    #     """
    #     Return selected eye locator
    #     """
    #     if not self._current_eye_loc:
    #         raise exceptions.EyeLocSelectionError(
    #             'No selected eye loc has been set.')
    #     return self._current_eye_loc

    # def _set_current_eye_loc(self, eye_loc):
    #     """
    #     Set select eye loc to given eye_loc and update view accordingly
    #     """
    #     self._current_eye_loc = eye_loc
    #     LOGGER.debug('self._current_eye_loc: {}'.format(
    #         self._current_eye_loc))
    #     self.view.set_current_eye_loc(eye_loc)
    #     # self._set_current_model_from_current_eye_loc()

    # def update_current_eye_loc(self):
    #     """
    #     Set the selected eye locator from current selection using the first one
    #     """
    #     if len(self.selected_eye_locs) > 1:
    #         display.message(
    #             'More than one eye locator is currently selected. Using'
    #             ' only the first one ({})'.format(
    #                 self.selected_eye_locs[0]))
    #     self._set_current_eye_loc(self.selected_eye_locs[0])

    def _push_model(self):
        self.update_core_model()

    #  __        __          __            ___ ___       __   __   __
    # |__) |  | |__) |    | /  `     |\/| |__   |  |__| /  \ |  \ /__`
    # |    \__/ |__) |___ | \__,     |  | |___  |  |  | \__/ |__/ .__/
    def check_naming_convention(self, convention=None):
        """
        Check if self.naming_convention of optionally given convention is a
        valid naming convention instance.
        :param convention: naming convention instance to check (optionnal)
        """
        if convention is None:
            convention = self.naming_convention
        LOGGER.info('Checking convention {} (type: {})'.format(
            convention, type(convention)))
        naming.check_convention(convention)

    def set_center(self, center_item):
        self.center_item = center_item

    def set_tip(self, tip_item):
        self.tip_item = tip_item

    def set_side(self, side):
        if self.center_item and self.tip_item:
            LOGGER.info("Using center and tip item's side by default...")
            LOGGER.debug('self.naming_convention: {}'.format(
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
        ind = logging_tools.Indent(0)
        LOGGER.info('self.naming_convention: {} ({})'.format(
            self.naming_convention, type(self.naming_convention)))
        if not self.naming_convention:
            raise NameError('Expected a naming convention, got: {}'.format(
                self.naming_convention))
        LOGGER.debug('self.naming_convention.get_name: {}'.format(
            self.naming_convention.get_name))
        LOGGER.debug('core_name: {}'.format(core_name))
        LOGGER.debug('item_type: {}'.format(item_type))
        LOGGER.debug('side: {}'.format(side))
        return self.naming_convention.get_name(core_name, item_type, side)

    def get_color(self, name):
        return self.colors.get(name)

    def finish_eyeball_creation(self):
        """Callback that allows pupil class to trigger iris finish creation."""
        self.eyeball.finish_creation()

    def finish_iris_creation(self):
        """Callback that allows pupil class to trigger iris finish creation."""
        self.iris.finish_creation()

    def update_core_model(self):
        LOGGER.info('Storing self.current_model into {}...'.format(
            self.eye_loc))
        # LOGGER.debug('{}self.val_data:'.format(SPACE))
        # pprint.pprint(self.val_data)
        LOGGER.debug('{}self.safe_val_data:'.format(SPACE))
        # pprint.pprint(self.safe_val_data)

        LOGGER.debug('{}self.type_data:'.format(SPACE))
        # pprint.pprint(self.type_data)

        updated_loc = self.core.store_model(self.current_model)
        LOGGER.info('Stored current_model into: {}'.format(updated_loc))

    @decorators.undoable
    def create_limb(self):
        """
        Create a new EyeModelLoc that holds a new model and initialize it
        """
        LOGGER.info('Creating new eye_loc...')
        self.eye_loc = self.core.create_eye_loc()
        LOGGER.info('{}Created new self.eye_loc: {}'.format(
            SPACE, self.eye_loc))

        LOGGER.info('Initializing eye_loc...')
        xforms.matrix_constraint(self.eye_loc, self.msh_grp)
        LOGGER.debug(self.selected_naming_convention)
        self.naming_convention = self.selected_naming_convention
        self.check_naming_convention()
        self.set_center(self.selected_center_item)
        self.set_tip(self.selected_tip_item)
        self.set_side(self.selected_side)
        self._init_primary_axis()
        self._init_abs_primary_axis()
        self._init_secondary_axis()
        self._init_radius()

    @decorators.undoable
    def create_msh(self):
        """
        Run the entire eye setup procedure based on user queried features.
        """
        for part in self.buildable_parts:
            part.create_msh()

        uvs.layout_uvs(
            part.system_msh.faces for part in self.buildable_parts
            if part.system_msh)

        self.update_core_model()

        LOGGER.debug('center_item: {}'.format(self.center_item))
        if self.center_item:
            LOGGER.debug('Placing eye_loc on Center Item...')
            self.core.place_eye_loc()
        self.core.select()
        # pprint.pprint(self.model.__dict__)

    @decorators.undoable
    def create_rig(self):
        """
        Run the entire eye setup procedure based on user queried features.
        """
        for eye_loc in self.selected_eye_locs:
            self._set_current_eye_loc(eye_loc)
            # self.set_current_model_from_loc(eye_loc)
            self.check_naming_convention()
            for part in self.buildable_parts:
                part.create_rig()

            for part in self.buildable_parts:
                part.add_ffd()
            LOGGER.debug('Done creating rig.')

    @property
    def current_eye_locs(self):
        """
        :return: a list of eye locators using first selected eye locators, or
        only current_eye_loc if none are currently selected
        :rtype: list
        """
        if self.selected_eye_locs:
            return self.selected_eye_locs
        return [self.current_eye_loc, ]

    @decorators.undoable
    def edit_uvs(self):
        for eye_loc in self.current_eye_locs:
            try:
                self._set_current_eye_loc(eye_loc)
                # self.set_current_model_from_loc(eye_loc)
                # self.print_current_model()

                if not self.global_setup_grp:
                    raise RuntimeError('Debug 1')

                for part in self.buildable_parts:
                    part.edit_uvs()
            except exceptions.EditUvStateError:
                raise exceptions.EditUvStateError(
                    'Eye {} was already in Edit UVs mode'.format(
                        self.current_eye_loc))
            except Exception:
                raise
            self.update_core_model()

            LOGGER.debug('uv_mshs:')
            for _ in self.uv_mshs:
                LOGGER.debug('{}- {}'.format(SPACE, _))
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

        if not self.global_setup_grp:
            raise RuntimeError('debug0')

        self.print_model_from_loc(self.current_eye_loc)
        # self.set_current_model_from_loc()
        if not self.global_setup_grp:
            raise RuntimeError('debug1')

        LOGGER.debug('uv_mshs:')
        for _ in self.uv_mshs:
            LOGGER.debug('{}- {}'.format(SPACE, _))

        if not self.global_setup_grp:
            raise RuntimeError('debug2')

        for part in self.buildable_parts:
            LOGGER.info('self.global_setup_grp (after set model): {}'.format(
                self.global_setup_grp))
            part.update_uvs()

        if not self.global_setup_grp:
            raise RuntimeError('debug3')

        for part in self.buildable_parts:
            part.delete_uv_msh()

        if not self.global_setup_grp:
            raise RuntimeError('debug4')

        self.update_core_model()

        if not self.global_setup_grp:
            raise RuntimeError('debug5')

        display.focus(self.mshs)
        uis.uv_editor()
        selection.select_items(self.mshs)
