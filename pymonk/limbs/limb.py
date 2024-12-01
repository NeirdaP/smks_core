from smks_core.pymonk.enums.pymonk_enum import PymonkEnum


class Limb(object):
    """
    In charge of:
        hierarchy attributes and connections
    """
    def __init__(self, model):
        """
        Args:
            model: LimbModel instance such as MayaLimbModel
        """
        super().__init__()
        self._model = model

        self._model_manager = None

        self._attribute = None
        self._hierarchy = None
        self._elements = None

        self._graph_representation = None

        self._guide = None
        self._mod = None
        self._rig = None
        self._post_rig = None

        self._progress = None

    def __repr__(self):
        return f'{self.__class__.__name__}({self.model})'

    @property
    def model(self):
        return self._model

    @property
    def hierarchy(self):
        return self._hierarchy

    @property
    def parent(self):
        return self.hierarchy.parent

    @property
    def progress(self):
        raise NotImplementedError()

    @property
    def guide(self):
        raise NotImplementedError()

    @property
    def mod(self):
        raise NotImplementedError()

    @property
    def rig(self):
        raise NotImplementedError()

    @property
    def post_rig(self):
        raise NotImplementedError()

    def set_level_of_detail(self, level, recursive):
        raise NotImplementedError()

    def delete(self, recursive: bool, protected_groups=None):
        raise NotImplementedError()
