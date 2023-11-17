from smks_core.logging import LOGGER


class BuildersManager(object):
    """
    Class that holds dicts for each builder groups (either, guide, mod or rig
    builder), allowing to get any builder class from its string name
    representation.
    """
    def __init__(self):
        super().__init__()
        self._guide_builders = dict()
        self._mod_builders = dict()
        self._rig_builders = dict()

    @property
    def builders(self):
        _builders = dict()
        _builders.update(self._guide_builders)
        _builders.update(self._mod_builders)
        _builders.update(self._rig_builders)
        return _builders

    def register_guide_builder(self, builder_class):
        self._guide_builders[builder_class.__name__] = builder_class

    def register_mod_builder(self, builder_class):
        self._mod_builders[builder_class.__name__] = builder_class

    def register_rig_builder(self, builder_class):
        self._rig_builders[builder_class.__name__] = builder_class

    def get_builder(self, builder_name):
        builder = self.builders.get(builder_name)
        assert builder, (f'Expected builder type from builder_name: '
                         f'{builder_name}, got: {builder}. Please register '
                         f'{builder_name} first.')
        return builder

    def get_builders(self, builder_names):
        assert isinstance(builder_names, tuple), (
            f'Expected a list of builder_names, got: {builder_names} of type: '
            f'{type(builder_names)}.')
        builders = []
        for i, name in enumerate(builder_names):
            LOGGER.info(f'   - {i}: {name}')
            assert name.endswith('Builder'), ('Expected a builder name ending '
                                              f'with \'Builder\', got: {name}.')
            builder = self.get_builder(name)
            assert builder, (f'Expected builder from name {name}, '
                             f'got: {builder}.')
            builders.append(builder)
        return builders
