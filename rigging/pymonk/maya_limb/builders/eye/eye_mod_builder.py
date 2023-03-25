from smks_core.logging import LOGGER, Indent
from smks_core.rigging.pymonk.maya_limb.builders.eye.eye_base_builder\
    import EyeBaseBuilder
from smks_core.utils.maya.uvs import layout_uvs
from .core import Core
from .cornea import Cornea
from .eyeball import Eyeball
from .iris import Iris
from .pupil import Pupil
from .specular import Specular
from ...pymel_limb_attributes import AttributesEnum
from ...pymel_limb_exceptions import ExistingModError


class EyeModBuilder(EyeBaseBuilder):
    def __init__(self, pymel_limb, limb_settings):
        super(EyeModBuilder, self).__init__(pymel_limb, limb_settings)
        self.core = Core(pymel_limb, limb_settings, self)
        self.cornea = Cornea(pymel_limb, limb_settings, self)
        self.eyeball = Eyeball(pymel_limb, limb_settings, self)
        self.iris = Iris(pymel_limb, limb_settings, self)
        self.pupil = Pupil(pymel_limb, limb_settings, self)
        self.specular = Specular(pymel_limb, limb_settings, self)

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
            self.cornea: True,
            self.eyeball: True,
            self.iris: True,
            self.pupil: True,
            self.specular: True,
            # self.eyelid: True,
        }

    @property
    def buildable_parts(self):
        """
        buildable parts

        :return: every part than can be built including core
        :rtype: list
        """
        return [part for part in self.parts if self.build_filter.get(part)]

    # @property
    # def builders(self):
    #     """
    #     builders
    #
    #     :return: every part than can be built and inherits from
    #     _abstract_builder
    #     :rtype: list
    #     """
    #     return [part for part in self.buildable_parts if isinstance(
    #         part, EyeBuilder)]

    def create(self):
        ind = Indent(0)
        LOGGER.info(f'{ind.nt(1)}Creating msh for: {self.pymel_limb} ...')
        LOGGER.debug(f'{ind.nt()}Initializing eye_loc_hierarchy...')

        try:
            self.core.initialize_eye_loc_hierarchy()
        except NameError as e:
            raise ExistingModError(f'Mod has already been built on '
                                   f'{self.pymel_limb}.\nWould you like to '
                                   f'rebuild it?')

        for part in self.buildable_parts:
            part.create_msh()

        LOGGER.debug(f'{ind.nt(2)}Setting UVs...')
        parts_to_map = [part.system_msh.faces for part in self.buildable_parts
                        if part.system_msh]
        LOGGER.info(f'{ind.nt(3)}parts_to_map:')
        for part in parts_to_map:
            LOGGER.info(f'{ind.nt(4)}- {part}')
        layout_uvs(parts_to_map)

        LOGGER.debug(f'{ind.nt(2)}center_item: {self.center_item}')
        if self.pymel_limb.get_guide_joints:
            LOGGER.debug(f'{ind.nt(3)}Placing eye_loc on Center Item...')
            # self.core.place_eye()

        LOGGER.debug(f'{ind.nt(2)}Selecting core...')
        self.core.select()
        LOGGER.info(f'Done creating msh for {self.pymel_limb}.\n')

    def delete(self):
        ind = Indent(0)
        LOGGER.info(f'{ind.nt()}Deleting mod for: {self.pymel_limb} ...')
        self.pymel_limb.get_connected_elements(AttributesEnum.SYSTEM_NODES)

    def finish_eyeball_creation(self):
        """Callback that allows pupil class to trigger iris finish creation."""
        self.eyeball.finish_creation()

    def finish_iris_creation(self):
        """Callback that allows pupil class to trigger iris finish creation."""
        self.iris.finish_creation()
