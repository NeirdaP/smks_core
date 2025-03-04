from smks_core.src.maya.display import display_hud_message
from smks_core.src.maya.nodes.shapes.enums import MayaShapeType
from smks_core.src.maya.selection.pymel import (get_selected_items,
                                                get_selected_edges)
from smks_core.src.maya.selection.pymel import (get_selected_items_of_type,
                                                get_selected_joints,
                                                get_selected_curves,
                                                get_selected_items_of_shape_type,
                                                get_selected_transforms)
from smks_core.src.exceptions import SelectionError


class MayaSceneMixin(object):
    """
    Generic controller with:
     - basic maya, selection functionalities (by object type, etc...)
     - naming convention selection
    """
    @property
    def selected_items(self):
        selected_items = get_selected_items()
        if not selected_items:
            raise SelectionError('Please select at least one item node.')
        return selected_items

    @property
    def ordered_selected_items(self):
        selected_items = get_selected_items(os=True, fl=True)
        if not selected_items:
            raise SelectionError('Please select at least one item node.')
        return selected_items

    @property
    def selected_transforms(self):
        selected_transforms = get_selected_transforms()
        if not selected_transforms:
            raise SelectionError('Please select at least one transform node.')
        return selected_transforms

    @property
    def selected_cameras(self):
        return get_selected_items_of_type('camera')

    @property
    def selected_joints(self):
        selected_joints = get_selected_joints()
        if not selected_joints:
            raise SelectionError('Please select at least one joint node.')
        return selected_joints

    @property
    def selected_curves(self):
        return get_selected_curves()

    @property
    def selected_ffd(self):
        # selected_ffd = selection.get_selected_items_of_type('lattice')
        selected_ffd = get_selected_items_of_shape_type(MayaShapeType.LATTICE)
        if selected_ffd:
            if len(selected_ffd) > 1:
                display_hud_message('Using only the last selected ffd')
            return selected_ffd[-1]
        else:
            raise RuntimeError('Please select a ffd first.')

    @property
    def selected_edges(self):
        return get_selected_edges()



