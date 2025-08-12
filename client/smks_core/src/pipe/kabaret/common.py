def find_closest_parent_of_type(child, object_types):
    """
    Recursively finds the closest parent of the specified type in the flow
    hierarchy. Useful to reuse components in different depth so that you can
    still get the same parent.

    object_types can be a single type or a tuple of rigging

    :param flow.Object child:
    :param Iterable[T]|type[T] object_types:
    :rtype: T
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
    .. codeauthor:: Steeve VINCENT <https://gitlab.com/firegreen>
    Check all parents to find an attribute corresponding to attribute_name
    :param kabaret_object: object from which we check parents
    :param attribute_name: the name of attribute to find
    :return: the corresponding attribute if it exists, None otherwise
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
    :param start_object: object from which we check parents
    :param attribute_name: the name of attribute to find
    :return: the corresponding attribute if it exists, None otherwise
    """
    parent = start_object._mng.parent
    while parent:
        try:
            return getattr(parent, attribute_name)
        except AttributeError:
            parent = parent._mng.parent
    return None


class KabaretAsset:
    name = 'FakeKabaretAsset'


def get_scene_info():
    raise NotImplementedError('Please implement if necessary')


def update_vray_attr_from_asset():
    raise NotImplementedError('Please implement if necessary')