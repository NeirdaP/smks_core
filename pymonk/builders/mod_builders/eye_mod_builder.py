import pymel.core as pm

from smks_core.logging import LOGGER, Indent
from smks_core.pymonk.builders.eye.abstract_eye_builder import (
    AbstractEyeBuilder)

from smks_core.maya.uvs import layout_uvs
from smks_core.pymonk.builders.eye.sub_builders.core_eye_builder import CoreEyeBuilder

from smks_core.pymonk.limbs.maya_limbs.model.model_attributes import (
    AttributesEnum as Ae)
from smks_core.pymonk.exceptions import ExistingModError


class EyeModBuilder(AbstractEyeBuilder):
    _DELETE_ATTRIBUTES = {Ae.SYSTEM_NODES, }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    @property
    def core(self):
        return 'EyeCoreModBuilder'

    @property
    def cornea(self):
        return 'CorneaBuilder'

    @property
    def eyeball(self):
        return 'EyeballBuilder'

    @property
    def iris(self):
        return 'IrisBuilder'

    @property
    def pupil(self):
        return 'PupilBuilder'

    @property
    def specular(self):
        return 'SpecularBuilder'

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
        LOGGER.info(f'{ind.nt(1)}Building rig for: {self} ...')
        LOGGER.debug(f'{ind.nt()}Initializing eye_loc_hierarchy...')

        sub_builders = self.sub_builders
        LOGGER.info('sub_builders:')
        for i, sub_builder in enumerate(sub_builders):
            LOGGER.info(f'sub_builder: {sub_builder}')
            if i == 0:
                LOGGER.info(f'self.limb_settings: {self.limb_settings}')
                LOGGER.info(f'part.limb_settings: {sub_builder.limb_settings}')
                # try:
                #     part.initialize_eye_loc_hierarchy()
                # except NameError as e:
                #     raise ExistingModError(f'Mod has already been built on '
                #                            f'{self}.\nWould you like to '
                #                            f'rebuild it?')

                sub_builder.initialize_eye_loc_hierarchy()

        for part in sub_builders:
            part.build()

        LOGGER.debug(f'{ind.nt(2)}Setting UVs...')
        parts_to_map = [part.system_msh.faces for part in sub_builders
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
