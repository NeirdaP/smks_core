def check_type(item: object, object_type, label: str=None):
    """

    Args:
        item: python object
        object_type: python object type
        label: optional label string

    Returns:
        True
    Raises:
        AssertionError: if item is not an instance of object_type
    """
    label_message = f'{label} of type ' if label else ''
    assert isinstance(item, object_type), (
        f'Expected {label_message}{object_type}, '
        f'got: {item} of type: {type(item)}')
    return True


def force_type(item: object, object_type):
    if isinstance(item, object_type):
        return item
    else:
        return object_type(item)
