from __future__ import annotations

# Standard Libraries
from typing import Any, Type


def check_type(item: Any, object_type: Type | list[Type] | tuple[Type, ...],
               label: str | None = None) -> bool:
    """
    Check if an item is an instance of a specified type or tuple of rigging.

    Args:
        item: Any Python object to check.
        object_type: The type or tuple of rigging to check against.
        label: Optional label to include in the error message.

    Returns:
        True if the item is of the correct type.

    Raises:
        TypeError: If the item is not an instance of the specified type or
        rigging.
    """
    if not isinstance(item, object_type):
        label_message = f'{label} of type ' if label else ''
        expected_type = (object_type if isinstance(object_type, tuple)
                         else (object_type,))
        expected_type_names = ', '.join(t.__name__ for t in expected_type)
        raise TypeError(
            f'Expected {label_message}{expected_type_names}, '
            f'got: {item} of type: {type(item).__name__}')
    return True


def check_types(iterable, object_type, label: str):
    """
    Check if an item is an instance of a specified type or tuple of rigging.

    Args:
        iterable: Any Python object to check.
        object_type: The type or tuple of rigging to check against.
        label: Optional label to include in the error message.

    Returns:
        True if the item is of the correct type.

    Raises:
        TypeError: If any item in iterable is not an instance of the specified
        type or rigging.
    """
    for item in iterable:
        check_type(item, object_type, label=label)


def force_type(item: object, object_type):
    if isinstance(item, object_type):
        return item
    else:
        return object_type(item)

def validate_typed_value(value, object_type, label='value'):
    check_type(value, object_type, label=label)
    return value
