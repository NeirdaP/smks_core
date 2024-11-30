from abc import ABC, abstractmethod

from smks_core.pymonk.limbs.models.limb_model import LimbModel


class AbstractLimb(ABC):
    """
    Class that wraps and controls a LimbModel. Eventually creates and
    initializes it if only a LimbSettings instance is passed to the
    constructor.
    """
    def __init__(self, model: LimbModel):
        super().__init__()

    @property
    @abstractmethod
    def model(self):
        ...

    @property
    @abstractmethod
    def parent(self):
        ...

    @property
    @abstractmethod
    def children(self) -> list:
        ...

    @property
    @abstractmethod
    def type(self):
        ...

    @property
    @abstractmethod
    def side(self):
        ...

    @property
    @abstractmethod
    def is_root(self):
        ...

    @property
    @abstractmethod
    def global_index(self):
        ...

    @property
    @abstractmethod
    def progress(self):
        ...

    @property
    @abstractmethod
    def guide(self):
        ...

    @property
    @abstractmethod
    def mod(self):
        ...

    @property
    @abstractmethod
    def rig(self):
        ...

    @property
    @abstractmethod
    def post_rig(self):
        ...

    @abstractmethod
    def set_level_of_detail(self, level, recursive):
        ...

    @abstractmethod
    def delete(self, recursive: bool, protected_groups=None):
        ...
