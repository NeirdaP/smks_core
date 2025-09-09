from typing import Iterable, T


def find_closest_parent_of_type(child: "flow.Object",
                                object_types: Iterable[T]|type[T]) -> T:
    """
    Recursively finds the closest parent of the specified type in the flow
    hierarchy. Useful to reuse components in different depth so that you can
    still get the same parent.

    object_types can be a single type or a tuple of rigging
    Args:
        child:
        object_types:

    Returns:
        Closest parent of one of the specified type(s)
    """
    if child is None:
        return None
    parent = child._mng.parent

    if parent:
        if isinstance(parent, object_types):
            return parent
        return find_closest_parent_of_type(parent, object_types)

    return None


def find_attr_in_flow(kabaret_object, attribute_name):
    """
    codeauthor:: Steeve VINCENT <https://gitlab.com/firegreen>
    Check all parents to find an attribute corresponding to attribute_name
    Args:
        kabaret_object: object from which we check parents
        attribute_name: the name of attribute to find

    Returns:
        the corresponding attribute if it exists, None otherwise
    """
    while kabaret_object:
        try:
            return getattr(kabaret_object, attribute_name)
        except AttributeError:
            parent = kabaret_object._mng.parent
            return find_attr_in_flow(parent, attribute_name)
    return None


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
    parent = start_object._mng.parent
    while parent:
        try:
            return getattr(parent, attribute_name)
        except AttributeError:
            parent = parent._mng.parent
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


class KabaretAsset:
    """Mock Kabaret Asset class"""
    @staticmethod
    def name():
        return 'FakeKabaretAsset'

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
