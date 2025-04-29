"""Update Item Shape."""
import pymel.core as pm

from smks_core.src.maya.decorators import undoable
from smks_core.src.maya.nodes.utils import add_nurbs_shape_to_item
from smks_core.src.maya.pymel_scene._selection import get_selected_items
from smks_core.src.maya.pymel_scene import select_items
from smks_core.src.maya.nodes.dag.shapes.utils import scale_shapes


@undoable
def add_shape_to_items(items, ref_shape_item, replace_shape=False):
    """Add Shape To Items."""
    for item in items:
        add_nurbs_shape_to_item(item, ref_shape_item,
                                replace_shape=replace_shape,
                                smart_resize=False)
    pm.delete(ref_shape_item)


def update_items_shape(
        items, shape_ref_item, replace_shape=True, mirror_axis='None',
        scale=(1, 1, 1), line_width=-1):
    """Update Items Shape."""
    selected_items = get_selected_items()
    for item in items:
        shape_ref_duplicate = pm.duplicate(shape_ref_item, rr=True,
                                           rc=True)[0]
        if scale != (1, 1, 1):
            scale_shapes(shape_ref_duplicate, scale=scale)
        add_nurbs_shape_to_item(item, shape_ref_duplicate,
                                replace_shape=replace_shape,
                                smart_resize=False,
                                line_width=line_width)
        pm.delete(shape_ref_duplicate)
    select_items(selected_items, replace=True)
