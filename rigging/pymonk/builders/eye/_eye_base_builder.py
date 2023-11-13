from abc import abstractmethod
from smks_core.rigging.pymonk.builders.abstract_eye_builder import (
    AbstractEyeBuilder)


class _BaseEyeBuilder(AbstractEyeBuilder):
    @abstractmethod
    def build(self):
        pass
