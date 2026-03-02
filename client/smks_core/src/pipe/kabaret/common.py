import smks_core.src.maya.core.nodes.dag.hierarchy


def find_attr_in_parents(start_object, attribute_name):
    """
    Check all parents to find an attribute corresponding to attribute_name
    Only designed for Organ Flow
    Args:
        start_object: object from which we check parents
        attribute_name: the name of attribute to find

    Returns:
        the corresponding attribute if it exists, None otherwise
    """
    parent = smks_core.src.maya.core.nodes.dag.hierarchy.parent
    while parent:
        try:
            return getattr(parent, attribute_name)
        except AttributeError:
            parent = smks_core.src.maya.core.nodes.dag.hierarchy.parent
    return None


def get_scene_info():
    """DEPRECATED function."""
    raise NotImplementedError('Please implement if necessary')


def update_vray_attr_from_asset():
    """DEPRECATED function. Useful with Maya Vray."""
    raise NotImplementedError('Please implement if necessary')


class KabaretProject:
    """Mock Kabaret Project class"""
    @staticmethod
    def name():
        return 'FakeKabaretProject'

    @staticmethod
    def path():
        return 'FakeKabaretProjectPath'


class KabaretAsset:
    """Mock Kabaret Asset class"""
    @staticmethod
    def name():
        return 'FakeKabaretAsset'

    @staticmethod
    def sources():
        return 'FakeKabaretAssetSourcesDirectory'

    @staticmethod
    def get_bake_output_name():
        return 'FakeBakeOutputName_BKSN'


class KabaretRoot:
    """Mock KabaretTask.root() method return value"""
    @staticmethod
    def project():
        """Mock KabaretTask.root().project() method return value"""
        return KabaretProject()


class KabaretTask:
    @staticmethod
    def root():
        return KabaretRoot()
