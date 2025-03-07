from collections import OrderedDict
from typing import Tuple, List

from smks_core.src.pymonk.settings.enums import GraphSettings
from smks_core.src.python.maths.vectors.data_formats import (Vector2,
                                                             Dimensions2,
                                                             BoundingBox2)
from smks_core.src.python.object_types import check_type, check_types
from supa.lib.py_tools.features.pymonk.view.body.tabs.graph_views.graph_items.exceptions import \
    NodeDirectionError


def get_units_from_pixels(value, factor=GraphSettings.GRID_UNIT):
    """Convert pixels into units."""
    vector2 = Vector2(*value)
    return vector2.divide(factor)


def get_pixels_from_units(value, factor=GraphSettings.GRID_UNIT):
    """Convert units into pixels."""
    vector2 = Vector2(*value)
    return vector2.scale(factor)


def get_dimensions_from_units(unit: int, units: Vector2) -> Dimensions2:
    check_type(unit, int, 'unit')
    check_types(units, int, 'units')
    return Dimensions2(*units.scale(unit))


def get_position_from_dimensions(dimensions: Dimensions2) -> Vector2:
    """Return top left corner position from dimensions"""
    return Vector2(*dimensions.scale(-0.5))


def get_bounding_box_from_dimensions(dimensions: Dimensions2) -> BoundingBox2:
    width = dimensions.width
    height = dimensions.height
    return BoundingBox2(min_x=width * -.5,
                        min_y=height * -.5,
                        max_x=width * .5,
                        max_y=height * .5)


def get_center_from_dimensions(dimensions: Dimensions2):
    """Returns half the dimensions."""
    return dimensions.scale(0.5)


def get_label_dimensions(dimensions: Dimensions2, margin: int):
    """Returns dimensions minus twice the margin."""
    return dimensions.subtract(margin * 2)


def get_axis_centers(unit: int, units: Vector2, axis: int) -> List[int]:
    dimensions = get_dimensions_from_units(unit, units)
    bounding_box = get_bounding_box_from_dimensions(dimensions)

    axis_min = (bounding_box.min_x, bounding_box.min_y)[axis]
    axis_units = (units.x, units.y)[axis]
    first_center = axis_min + (unit // 2)
    return [first_center + (unit * i) for i in range(axis_units)]


def get_splits(unit: int, units: Vector2,
               dimensions: Dimensions2) -> List[Tuple[Vector2, Vector2]]:
    """
    Returns:
        list of tuples, each representing 2 point coordinates (x1, y1),
        (x2, y2)
    """
    x_units = int(units.x)
    y_units = int(units.y)
    width = dimensions.width
    height = dimensions.height
    bounding_box = get_bounding_box_from_dimensions(dimensions)
    min_x = bounding_box.min_x
    min_y = bounding_box.min_y
    max_x = bounding_box.max_x
    max_y = bounding_box.max_y

    splits = []
    if x_units > 1:
        first_split = min_x + unit
        for i in range(x_units - 1):
            x_split_points = []
            for y in (min_y, max_y):
                x = first_split + (unit * i)
                if x > width:
                    raise ValueError(f'x ({x}) cannot be superior to width '
                                     f'({width}).')
                x_split_points.append(Vector2(x, y))
            splits.append((x_split_points[0], x_split_points[1]))

    if y_units > 1:
        first_split = min_y + unit
        for i in range(y_units - 1):
            y_split_points = []
            for x in (min_x, max_x):
                y = first_split + (unit * i)
                if y > height:
                    raise ValueError(f'y ({y}) cannot be superior to height '
                                     f'({height}).')
                y_split_points.append(Vector2(x, y))
            splits.append((y_split_points[0], y_split_points[1]))
    return splits


def get_slots_from_centers_and_sub_parts(x_centers: List,
                                         y_centers: List,
                                         direction: Vector2,
                                         secondary_direction: Vector2,
                                         sub_parts: Tuple) -> OrderedDict:
    """

    Args:
        x_centers:
        y_centers:
        direction:
        secondary_direction:
        sub_parts:

    Returns:
        An OrderedDict of slot positions for every sub parts.
    """
    slots = OrderedDict()
    if direction.x and not direction.y:
        if direction.x < 0:
            x_centers.reverse()
        if secondary_direction.y < 0:
            y_centers.reverse()
        for y, sub_type in zip(y_centers, sub_parts):
            slots[sub_type] = [(x, y) for x in x_centers]
    elif direction.y and not direction.x:
        if direction.y < 0:
            y_centers.reverse()
        if secondary_direction.x < 0:
            x_centers.reverse()
        for x, sub_type in zip(x_centers, sub_parts):
            slots[sub_type] = [(x, y) for y in y_centers]
    else:
        NodeDirectionError(f'Expected one direction x or y, got: '
                           f'{direction.x}, {direction.y}.')
    return slots
