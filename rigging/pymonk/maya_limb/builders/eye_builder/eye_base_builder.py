from smks_core.logging import LOGGER, Indent
from smks_core.rigging.pymonk.maya_limb.builders.base_builder import BaseBuilder
from .core import Core
from .cornea import Cornea
from .eyeball import Eyeball
from .iris import Iris
from .pupil import Pupil
from .specular import Specular


class EyeBaseBuilder(BaseBuilder):
    def __init__(self, pymel_limb, limb_settings):
        super(EyeBaseBuilder, self).__init__(pymel_limb, limb_settings)

        LOGGER.info('Using {} as self.eye_loc...'.format(pymel_limb))
        self.eye_loc = pymel_limb

        self.radius =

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
        # self._initialize()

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

    def create(self):
        raise NotImplementedError('Please make sure to implement create method')
