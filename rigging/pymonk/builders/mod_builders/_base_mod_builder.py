from smks_core.rigging.pymonk.builders.mod_builders._abstract_mod_builder import \
    _AbstractModBuilder


class _BaseModBuilder(_AbstractModBuilder):

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    def build(self):
        pass
