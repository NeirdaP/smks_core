import pymel.core as pm

from smks_core.logging import LOGGER, Indent
from smks_core.pymonk.builders.abstract_eye_builder import (
    AbstractEyeBuilder)

from smks_core.maya.uvs import layout_uvs
from smks_core.pymonk.builders.eye.core_eye_builder import CoreEyeBuilder

from smks_core.pymonk.limbs.maya_limbs.model.model_attributes import (
    AttributesEnum as Ae)
from smks_core.pymonk.pymonk_exceptions import ExistingModError


class EyeModBuilder(AbstractEyeBuilder):
    _DELETE_ATTRIBUTES = {Ae.SYSTEM_NODES, }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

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

    def build(self):
        ind = Indent(0)
        LOGGER.info(f'{ind.nt(1)}Creating msh for: {self} ...')
        LOGGER.debug(f'{ind.nt()}Initializing eye_loc_hierarchy...')

        buildable_parts = self.buildable_parts
        LOGGER.info('buildable_parts:')
        for part in buildable_parts:
            LOGGER.info(f'part: {part}')
            if isinstance(part, CoreEyeBuilder):
                LOGGER.info(f'self.limb_settings: {self.limb_settings}')
                LOGGER.info(f'part.limb_settings: {part.limb_settings}')
                try:
                    part.initialize_eye_loc_hierarchy()
                except NameError as e:
                    raise ExistingModError(f'Mod has already been built on '
                                           f'{self}.\nWould you like to '
                                           f'rebuild it?')

        for part in buildable_parts:
            part.create_msh()

        LOGGER.debug(f'{ind.nt(2)}Setting UVs...')
        parts_to_map = [part.system_msh.faces for part in buildable_parts
                        if part.system_msh]
        LOGGER.debug(f'{ind.nt(3)}parts_to_map:')
        for part in parts_to_map:
            LOGGER.debug(f'{ind.nt(4)}- {part}')
        layout_uvs(parts_to_map)

        LOGGER.debug(f'{ind.nt(2)}center_item: {self.center_item}')
        if self.guide_joints:
            LOGGER.debug(f'{ind.nt(3)}Placing eye_loc on Center Item...')
            # self.core.place_eye()

        LOGGER.debug(f'{ind.nt(2)}Selecting core...')
        self.core.select()
        LOGGER.info(f'Done creating msh for {self}.\n')

    def finish_eyeball_creation(self):
        """Callback that allows pupil class to trigger iris finish creation."""
        self.eyeball.finish_creation()

    def finish_iris_creation(self):
        """Callback that allows pupil class to trigger iris finish creation."""
        self.iris.finish_creation()

    def delete_mod(self, recursive=False):
        """
        Runs usual delete and runs it on every part
        :return:
        """
        LOGGER.info('Running delete mod from EyeModBuilder')
        for part in self.parts:
            part.delete_mod()
        pm.delete(self.msh_grp)
