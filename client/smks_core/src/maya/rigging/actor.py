"""actor.py."""
import sys

import pymel.core as pm

from smks_core.src.exceptions import InputError

from smks_core.src.pipe.kabaret.burrow.assets import get_bake_output_name


def get_size_from_items(items):
    """
    :param items: list of maya items
    :return: size (float)
    """

    if not items:
        raise InputError('Expected an items list with at '
                                              'least one item to get size from,'
                                              ' got \'{}\''.format(items))
    # this value should be 3, for x, y, z
    vector_length = 3

    bbox = pm.exactWorldBoundingBox(items)
    size = max([extreme[1] - extreme[0]
                for extreme in [bbox[axis_index:len(bbox):vector_length]
                                for axis_index in range(vector_length)]])
    if not sys.float_info.min < abs(size) < sys.float_info.max:
        raise ValueError('abs(size) is out of valid range'.format(abs(size)))
    return size


def get_settings(add_fly, naming_convention):
    settings = [naming_convention.get_first_controller_name(),
                naming_convention.get_second_controller_name()]
    if add_fly:
        settings.append(naming_convention.get_third_controller_name())
    return settings


def add_to_bake_output_set(items, asset):
    set_name = get_bake_output_name(asset)
    if pm.objExists(set_name):
        pm.sets(set_name, edit=True, addElement=items)
    else:
        pm.sets(items, name=set_name)
