import sys
from typing import List, Union

import pymel.core as pm
from pymel.core.nodetypes import Transform

from smks_core.src.maths.matrices.utils import mult_mtx_pos
from smks_core.src.maya.nodes.dag.shapes.get.pymel import get_shapes
from smks_core.src.maths.vectors.data_formats import (BoundingBox3,
                                                      Dimensions3,
                                                      Vector3)
from smks_core.src.maths.vectors.utils import get_center_from_dimensions
from smks_core.src.python.object_types import check_types


def get_b_box(item):
    if pm.objExists(item) == 0:
        raise NameError(f"Item '{item}' doesn't exist.")

    b_box = pm.exactWorldBoundingBox(item)
    return b_box


def get_shape_world_bounding_box(shape, world_mtx):
    box_min = shape.boundingBoxMin.get()
    box_max = shape.boundingBoxMax.get()
    corners = []
    for i in range(8):
        pos = [box_max[0] if (i & 1) else box_min[0],
               box_max[1] if ((i >> 1) & 1) else box_min[1],
               box_max[2] if ((i >> 2) & 1) else box_min[2]]
        corners.append(pos)
    box_min = [sys.float_info.max] * 3
    box_max = [-sys.float_info.max] * 3
    for pos in corners:
        world_pos = mult_mtx_pos(mtx=world_mtx, pos=pos)
        for i in range(3):
            box_min[i] = min(box_min[i], world_pos[i])
            box_max[i] = max(box_max[i], world_pos[i])
    return box_min, box_max


def check_bbox(bbox: BoundingBox3, max_float: float=10000,
               min_float: float=0.01):
    dimensions = get_dimensions_from_b_box(bbox)
    for coordinate in dimensions:
        if not min_float < abs(coordinate) < max_float:
            raise ValueError(f'Expected a value between {min_float} and '
                             f'{max_float}, got: {coordinate}.')


def get_items_bounding_box(items: List[Union[str, Transform]],
                           include_shapes=True, max_float=10000,
                           min_float=0.01):
    """
    Get a bounding bow based on given item's transform coordinates.
    Args:
        items:
        include_shapes: Set to True to include shapes bounding boxes to the
        overall bounding box calculation. defaults to True
        max_float:
        min_float:

    Returns:

    """
    box_min = [sys.float_info.max] * 3
    box_max = [-sys.float_info.max] * 3
    for item in items:
        world_mtx = pm.xform(item, query=True, matrix=True, ws=True)
        if include_shapes:
            shapes = get_shapes(item)
            for shape in shapes:
                shape_min, shape_max = get_shape_world_bounding_box(
                    shape=shape,
                    world_mtx=world_mtx)
                for i in range(3):
                    box_min[i] = min(box_min[i], shape_min[i])
                    box_max[i] = max(box_max[i], shape_max[i])
        else:
            world_pos = pm.xform(item, query=True, t=True, ws=True)
            for i in range(3):
                box_min[i] = min(box_min[i], world_pos[i])
                box_max[i] = max(box_max[i], world_pos[i])

    bbox = BoundingBox3(*tuple(box_min + box_max))
    # check_bbox(bbox, max_float=max_float, min_float=min_float)
    return bbox


def get_dimensions_from_b_box(b_box: BoundingBox3) -> Dimensions3:
    """
    Calculate the dimensions of a bounding box.

    Args:
        b_box: A List representing the bounding box coordinates
            (min_x, min_y, min_z, max_x, max_y, max_z).

    Returns:
        A list of three floats representing the dimensions (width, height,
        depth) of the bounding box.
    """
    box_min = b_box[:3]
    box_max = b_box[3:]
    return Dimensions3(*[abs(box_max[i] - box_min[i]) for i in range(3)])


def get_node_dimensions(node):
    return get_dimensions_from_b_box(get_b_box(node))


def get_dimensions(items: List[Union[str, Transform]]) -> Dimensions3:
    """
    Get the total width, height and depth dimensions of the given items list.
    Args:
        items: list of items (list)

    Returns:
        x, y and z dimensions (width, height, depth) of the given items list.
    """
    check_types(items, (str, Transform), 'items')
    for item in items:
        if pm.objExists(item) == 0:
            raise NameError(f"Item '{item}' doesn't exist.")
    b_box = get_items_bounding_box(items)
    return get_dimensions_from_b_box(b_box)


def get_item_bounding_box(item):
    bbox = get_items_bounding_box([item, ])
    return bbox


def get_bounding_box_center(bbox) -> Vector3:
    dimensions = get_dimensions_from_b_box(bbox)
    return get_center_from_dimensions(bbox, dimensions)


def get_items_bounding_box_center(items) -> Vector3:
    # bbox = get_item_bounding_box(item)
    bbox = get_items_bounding_box(items)
    dimensions = get_dimensions(items)
    center = []
    for i in range(3):
        center.append(bbox[i] + dimensions[i] * .5)
    return Vector3(center)

def get_transforms_bounding_box(transforms):
    """
    Function that returns the bounding box for every given transform's center.
    :param transforms:
    :return: list
    """
    x_values = []
    y_values = []
    z_values = []
    for item in transforms:
        x_values.append(pm.xform(item, q=True, ws=True, t=True)[0])
        y_values.append(pm.xform(item, q=True, ws=True, t=True)[1])
        z_values.append(pm.xform(item, q=True, ws=True, t=True)[2])
    return (min(x_values), min(y_values), min(z_values),
            max(x_values), max(y_values), max(z_values))


def get_dimensions_from_transforms(items):
    """
    Get a min-max bounding box that covers all given transform items' center.
    :param items:
    :return:
    """
    b_box = get_transforms_bounding_box(items)
    return get_dimensions_from_b_box(b_box)

def get_max_bounding_size(dimensions):
    size = max(dimensions)
    return size if size >= 0.01 else 1.0


def create_plane_from_items_bounding_box(transforms: list,
                                         parent: pm.PyNode=None):
    """
    Create a poly plane that is centered at the average of given item's
    bounding box.
    Args:
        transforms: list of transform nodes.
        parent: optional parent

    Returns:

    """
    bbox = get_items_bounding_box(transforms, include_shapes=False)
    dimensions = get_dimensions_from_b_box(bbox)
    center = get_bounding_box_center(bbox)
    transform, poly_plane_node = pm.polyPlane(width=dimensions[0],
                                              height=dimensions[2])
    pm.xform(transform, ws=True, t=center)
    if parent:
        pm.parent(transform, parent)
    return transform
