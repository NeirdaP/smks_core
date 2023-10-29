import pymel.core as pm

from smks_core.logging import LOGGER, Indent

from smks_core.utils.maya.uvs import layout_uvs

from smks_core.rigging.pymonk.builders.eye.eye_base_builder \
    import EyeBaseBuilder
from smks_core.rigging.pymonk.limbs.maya_limbs.pymel_limbs.\
    pymel_limb_attributes import AttributesEnum
from smks_core.rigging.pymonk.limbs.maya_limbs.pymel_limbs.\
    pymel_limb_exceptions import ExistingModError


class EyeModBuilder(EyeBaseBuilder):
    _DELETE_ATTRIBUTES = (AttributesEnum.SYSTEM_NODES, )

    def __init__(self, pymel_limb, limb_settings):
        super(EyeModBuilder, self).__init__(pymel_limb, limb_settings)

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
        LOGGER.debug(f'{ind.nt(3)}parts_to_map:')
        for part in parts_to_map:
            LOGGER.debug(f'{ind.nt(4)}- {part}')
        layout_uvs(parts_to_map)

        LOGGER.debug(f'{ind.nt(2)}center_item: {self.center_item}')
        if self.pymel_limb.get_guide_joints:
            LOGGER.debug(f'{ind.nt(3)}Placing eye_loc on Center Item...')
            # self.core.place_eye()

        LOGGER.debug(f'{ind.nt(2)}Selecting core...')
        self.core.select()
        LOGGER.info(f'Done creating msh for {self.pymel_limb}.\n')

    def finish_eyeball_creation(self):
        """Callback that allows pupil class to trigger iris finish creation."""
        self.eyeball.finish_creation()

    def finish_iris_creation(self):
        """Callback that allows pupil class to trigger iris finish creation."""
        self.iris.finish_creation()

    def delete_mod(self):
        """
        Runs usual delete and runs it on every part
        :return:
        """

        LOGGER.info('Running delete mod from EyeModBuilder')
        for part in self.parts:
            part.delete_mod()
        pm.delete(self.msh_grp)
