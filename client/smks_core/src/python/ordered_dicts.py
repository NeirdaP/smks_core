# Standard Libraries
from collections import OrderedDict


def increment_key_index(odict: OrderedDict, key: str) -> OrderedDict:
    # Convert OrderedDict to a list of items
    items = list(odict.items())

    # Find the index of the key
    index = next((i for i, item in enumerate(items) if item[0] == key), None)

    # If key not found or is already at the last position, do nothing
    if index is None or index == len(items) - 1:
        return odict

    # Swap the key with the one after it
    items[index], items[index + 1] = items[index + 1], items[index]

    # Create a new OrderedDict from the modified list of items
    return OrderedDict(items)


def decrement_key_index(odict: OrderedDict, key: str) -> OrderedDict:
    # Convert OrderedDict to a list of items
    items = list(odict.items())

    # Find the index of the key
    index = next((i for i, item in enumerate(items) if item[0] == key), None)

    # If key not found or is already at the first position, do nothing
    if index is None or index == 0:
        return odict

    # Swap the key with the one before it
    items[index], items[index - 1] = items[index - 1], items[index]

    # Create a new OrderedDict from the modified list of items
    return OrderedDict(items)
