from abc import abstractmethod

from smks_core.rigging.pymonk.maya_limb.builders.eye.core import Core
from smks_core.rigging.pymonk.maya_limb.builders.eye.cornea import Cornea
from smks_core.rigging.pymonk.maya_limb.builders.eye.eye_abstract_builder \
    import \
    EyeAbstractBuilder
from smks_core.rigging.pymonk.maya_limb.builders.eye.eyeball import Eyeball
from smks_core.rigging.pymonk.maya_limb.builders.eye.iris import Iris
from smks_core.rigging.pymonk.maya_limb.builders.eye.pupil import Pupil
from smks_core.rigging.pymonk.maya_limb.builders.eye.specular import Specular


class EyeBaseBuilder(EyeAbstractBuilder):
    def __init__(self, pymel_limb, limb_settings):
        super(EyeBaseBuilder, self).__init__(pymel_limb, limb_settings)

        # self._current_eye_loc = None
        # self._initialize()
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

    #  __        __          __            ___ ___       __   __   __
    # |__) |  | |__) |    | /  `     |\/| |__   |  |__| /  \ |  \ /__`
    # |    \__/ |__) |___ | \__,     |  | |___  |  |  | \__/ |__/ .__/
    @abstractmethod
    def build(self):
        pass

    @abstractmethod
    def delete(self):
        pass
