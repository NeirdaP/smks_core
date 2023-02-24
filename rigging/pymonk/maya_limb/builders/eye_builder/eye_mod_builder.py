from smks_core.logging import LOGGER, Indent
from smks_core.rigging.pymonk.maya_limb.builders.eye_builder.eye_base_builder\
    import EyeBaseBuilder
from smks_core.utils.maya.uvs import layout_uvs
from .core import Core
from .cornea import Cornea
from .eyeball import Eyeball
from .iris import Iris
from .pupil import Pupil
from .specular import Specular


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
            self.cornea: False,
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
        LOGGER.info('{}Creating msh for: {} ...'.format(
            ind.nt(1), self.pymel_limb))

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
        layout_uvs(parts_to_map)
        # LOGGER.setLevel(logging.INFO)

        # self.update_core_model()

        LOGGER.debug(
            '{}center_item: {}'.format(ind.nt(2), self.center_item))
        if self.pymel_limb.get_guide_joints:
            LOGGER.debug(
                '{}Placing eye_loc on Center Item...'.format(ind.nt(3)))
            self.core.place_eye()

        LOGGER.debug('{}Selecting core...'.format(ind.nt(2)))
        self.core.select()
        # pprint.pprint(self.model.__dict__)
        LOGGER.info('Done creating msh for {}.\n'.format(self.pymel_limb))
        # raise RuntimeError('STOP')

    def finish_eyeball_creation(self):
        """Callback that allows pupil class to trigger iris finish creation."""
        self.eyeball.finish_creation()

    def finish_iris_creation(self):
        """Callback that allows pupil class to trigger iris finish creation."""
        self.iris.finish_creation()
