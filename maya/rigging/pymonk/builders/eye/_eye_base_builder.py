from abc import abstractmethod
from smks_core.maya.rigging.pymonk.builders.abstract_eye_builder import (
    AbstractEyeBuilder)


class _BaseEyeBuilder(AbstractEyeBuilder):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    @abstractmethod
    def build(self):
        pass
