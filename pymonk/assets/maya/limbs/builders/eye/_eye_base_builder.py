from abc import abstractmethod
from smks_core.pymonk.assets.maya.limbs.builders.eye.abstract_eye_builder import (
    AbstractEyeBuilder)


class _BaseEyeBuilder(AbstractEyeBuilder):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    @abstractmethod
    def build(self):
        pass
