# import pprint
from smks_core.utils.maya import axes
from smks_core.utils.maya import decorators
from smks_core.utils.maya import display
from smks_core.utils.maya import joints
from smks_core.utils.maya import references
from smks_core.utils.maya import selection
from smks_core.utils.maya import uis
from smks_core.utils.maya import xforms
from smks_core.utils.maya import uvs
from smks_core.logging import LOGGER, SPACE, Indent
from smks_core.naming_conventions import DEFAULT_NAMING_CONVENTION
from smks_core import naming_conventions
from smks_core.naming_conventions._abstract_naming_convention import \
    NamingConvention
from smks_core.rigging.eye.exceptions import ReferencedGeometryError
from smks_core.rigging.eye.exceptions import EyeLocSelectionError
from smks_core.rigging.eye.exceptions import NoEyeMeshesError
from supa.lib.py_tools.features.rig_eye.controller._view_controller import ViewController
# from ._model_controller import ModelController
from smks_core.rigging.pymonk.limb_settings.body_limbs.eye.settings import DefaultSettings
from smks_core.rigging.eye.builders import EyeBuilder, Core, Cornea, Eyeball
from smks_core.rigging.eye.builders import Iris, Pupil, Specular


class EyeController(
    ViewController, DefaultSettings
    # ModelController,
):
    #  __   __   __   __   ___  __  ___    ___  __
    # |__) |__) /  \ |__) |__  |__)  |  | |__  /__`
    # |    |  \ \__/ |    |___ |  \  |  | |___ .__/
    @property
    def selected_naming_convention(self):
        convention = DEFAULT_NAMING_CONVENTION
        check1 = isinstance(convention, NamingConvention)
        LOGGER.debug('check1: {}'.format(check1))
        check2 = naming_conventions.check_convention(convention)
        LOGGER.debug('check2: {}'.format(check2))
        return convention

    @property
    def eye_loc(self):
        return self._eye_loc

    @eye_loc.setter
    def eye_loc(self, eye_loc):
        self._eye_loc = eye_loc
        LOGGER.info('self.eye_loc is now: {}'.format(
            self.eye_loc, type(self.eye_loc)))
        self._set_current_eye_loc(self._eye_loc)
        self._update_view_model()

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
        return [part for part in self.parts if self.build_filter.get(part)]

    @property
    def builders(self):
        """
        builders

        :return: every part than can be built and inherits from
        _abstract_builder
        :rtype: list
        """
        return [part for part in self.buildable_parts if isinstance(
            part, EyeBuilder)]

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
        # selected_eye_locs = get_selected_eye_locs()
        selected_eye_locs = selected_eye_locs()
        if not selected_eye_locs:
            raise EyeLocSelectionError(
                'Select at least one Eye Locator first.')
        return selected_eye_locs

    def __init__(self):
        super(EyeController, self).__init__()

        # Builders
        self.core = Core(self)
        self.cornea = Cornea(self)
        self.eyeball = Eyeball(self)
        self.iris = Iris(self)
        self.pupil = Pupil(self)
        self.specular = Specular(self)

        self.parts = (
            self.core,
            self.cornea,
            self.eyeball,
            self.iris,
            self.pupil,
            self.specular,
            # self.eyelid,
        )

        self.build_filter = {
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

    # def _push_model(self):
    #     self.update_core_model()

    @staticmethod
    def _get_name_from_convention(
            naming_convention, core_name, item_type, side=None):
        LOGGER.debug('naming_convention: {} ({})'.format(
            naming_convention, type(naming_convention)))
        if not naming_convention:
            raise NameError('Expected a naming convention, got: {}'.format(
                naming_convention))
        LOGGER.debug('naming_convention.get_name: {}'.format(
            naming_convention.get_name))
        LOGGER.debug('core_name: {}'.format(core_name))
        LOGGER.debug('item_type: {}'.format(item_type))
        LOGGER.debug('side: {}'.format(side))
        return naming_convention.get_name(core_name, item_type, side)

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
        naming_conventions.check_convention(convention)

    def set_center(self, center_item):
        LOGGER.info('Setting self.center_item to: {} ({})'.format(
            center_item, type(center_item)))
        self.center_item = center_item
        LOGGER.info('self.center_item to: {} ({})'.format(
            self.center_item, type(self.center_item)))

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
            self.side = side if side else None

    def get_name(self, core_name, item_type, side=None):
        """
        Common method to get any new created item's name according to defined
        naming convention.
        """
        return self._get_name_from_convention(
            self.naming_convention, core_name, item_type, side=side)

    def get_eye_loc_name(self, indent=0):
        """
        Common method to get any new created item's name according to selected
        naming convention.
        """
        ind = Indent(indent)
        LOGGER.info('Getting eye_loc name...')
        LOGGER.info('{}self.selected_side: {}'.format(
            ind.nt(1), self.selected_side))
        LOGGER.info('{}self.selected_naming_convention: {}'.format(
            ind.nt(1), self.selected_naming_convention))
        eye_loc_name = self._get_name_from_convention(
            self.selected_naming_convention, 'eye', 'locator',
            side=self.selected_side)
        LOGGER.info('{}Returning name: {}'.format(ind.nt(2), eye_loc_name))
        return eye_loc_name

    def get_color(self, name):
        return self.colors.get(name)

    def finish_eyeball_creation(self):
        """Callback that allows pupil class to trigger iris finish creation."""
        self.eyeball.finish_creation()

    def finish_iris_creation(self):
        """Callback that allows pupil class to trigger iris finish creation."""
        self.iris.finish_creation()

    def _init_limb(self, indent=0):
        """
        Set values that only controller can acces (such as view properties)
        in newly created eye locator.
        :return: None
        :rtype: Nonetype
        """
        ind = Indent(indent)
        LOGGER.debug('{}Initializing eye_loc model...'.format(ind.nt()))

        self.eye_loc.set_value(
            'naming_convention', self.selected_naming_convention)
        self.check_naming_convention()
        self.set_center(self.selected_center_item)
        self.set_tip(self.selected_tip_item)
        self.set_side(self.selected_side)
        self._init_primary_axis()
        self._init_abs_primary_axis()
        self._init_secondary_axis()
        self._init_radius()

    @decorators.undoable
    def create_limb(self, indent=0):
        """
        Create a new EyeModelLoc that holds a new model and initialize it
        """
        ind = Indent(indent)
        LOGGER.info('{}Creating new eye_loc...'.format(ind.nt()))
        LOGGER.info('{}self.selected_naming_convention {}'.format(
            ind.nt(1), self.selected_naming_convention))

        self.core.create_eye_loc()

        LOGGER.debug('{}Created new self.eye_loc: {}'.format(
            ind.nt(1), self.eye_loc))

        self._init_limb()

    @decorators.undoable
    def create_msh(self, indent=0):
        """
        Run the entire eye setup procedure based on user queried features.
        """
        ind = Indent(indent)
        for eye_loc in self.selected_eye_locs:
            LOGGER.info('Using {} as self.eye_loc...'.format(eye_loc))
            self.eye_loc = eye_loc
            LOGGER.info('{}self.eye_loc: {}'.format(ind.nt(1), self.eye_loc))

            LOGGER.debug(
                '{}Initializing eye_loc_hierarchy...'.format(ind.nt()))
            self.core.initialize_eye_loc_hierarchy()

            for part in self.buildable_parts:
                part.create_msh()

            # import logging
            # LOGGER.setLevel(logging.DEBUG)

            LOGGER.debug('{}Setting UVs...'.format(ind.nt(2)))
            parts_to_map = [
                part.system_msh.faces for part in self.buildable_parts
                if part.system_msh]
            LOGGER.info('{}parts_to_map:'.format(ind.nt(3)))
            for part in parts_to_map:
                LOGGER.info('{}- {}'.format(ind.nt(4), part))
            uvs.layout_uvs(parts_to_map)
            # LOGGER.setLevel(logging.INFO)

            # self.update_core_model()

            LOGGER.debug(
                '{}center_item: {}'.format(ind.nt(2), self.center_item))
            if self.center_item:
                LOGGER.debug(
                    '{}Placing eye_loc on Center Item...'.format(ind.nt(3)))
                self.core.place_eye_loc()

            LOGGER.debug('{}Selecting core...'.format(ind.nt(2)))
            self.core.select()
            # pprint.pprint(self.model.__dict__)
            LOGGER.info('Done creating msh.')

    @decorators.undoable
    def create_rig(self):
        """
        Run the entire eye setup procedure based on user queried features.
        """
        for eye_loc in self.selected_eye_locs:
            # self._set_current_eye_loc(eye_loc)
            # self.set_current_model_from_loc(eye_loc)
            self.eye_loc = eye_loc
            # self.check_naming_convention()
            for part in self.buildable_parts:
                part.create_rig()

            for part in self.buildable_parts:
                part.add_ffd()
            LOGGER.info('Done creating rig.')

    def check_mshs(self):
        LOGGER.debug('mshs: {}'.format(self.mshs))
        if not self.mshs:
            raise NoEyeMeshesError(
                'Eye Locator \' {} \' has no geometries yet.\n'
                'Please Create Eye Meshes first.'.format(self.eye_loc))

    def check_referenced_mshs(self):
        LOGGER.debug('mshs:')
        referenced = []
        for _ in self.mshs:
            LOGGER.debug('{}- {}'.format(SPACE, _))
            referenced.append(references.node_is_referenced(_))
            if referenced[-1]:
                LOGGER.warning('msh {} is a referenced node.'.format(_))

        LOGGER.info('referenced: {}'.format(referenced))
        if any(referenced):
            raise ReferencedGeometryError(
                'The geometries of \' {} \' are referenced in this scene.\n'
                'Please always edit UVs from a non referenced scene '
                '(Mod scene).'.format(self.eye_loc))

    @decorators.undoable
    def toggle_edit_uvs_button_state(self):
        for eye_loc in self.selected_eye_locs:
            self.eye_loc = eye_loc
            self.check_mshs()
            self.check_referenced_mshs()
            for part in self.buildable_parts:
                part.edit_uvs()
            self.edit_uvs()

    @decorators.undoable
    def edit_uvs(self):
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
        LOGGER.debug('uv_mshs:')
        for _ in self.uv_mshs:
            LOGGER.debug('{}- {}'.format(SPACE, _))

        for part in self.buildable_parts:
            LOGGER.info('self.global_setup_grp (after set model): {}'.format(
                self.global_setup_grp))
            part.update_uvs()

        for part in self.buildable_parts:
            part.delete_uv_msh()

        display.focus(self.mshs)
        uis.uv_editor()
        selection.select_items(self.mshs)
