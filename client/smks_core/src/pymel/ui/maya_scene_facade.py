import pymel.core as pm
from pymel.core import MeshVertex
from pymel.core.nodetypes import Transform, NurbsCurve

# Core
from smks_core.src.exceptions import SelectionError, NoSelectedDeformableError

# Core - Utils
from smks_core.src.smks_utils.logging import LOGGER

# Core - Maya
from smks_core.src.maya.animation.utils import get_selected_time_range
from smks_core.src.maya.get_type_objects import get_selected_curves
from smks_core.src.maya.nodes.dag.shapes.enums import MayaShapeType
from smks_core.src.maya.selection.api import selection_to_vertex_names

# Core - Maya - Ui
from smks_core.src.maya.ui.messages import display_hud_message


# Core - Pymel
from smks_core.src.pymel.core.nodes.selection import (get_selected_items,
                                            get_selected_transforms,
                                            get_selected_deformables,
                                            get_selected_items_of_type,
                                            get_selected_joints,
                                            get_selected_items_of_shape_type,
                                            get_selected_deformers,
                                            get_selected_sets,
                                            get_selected_meshes,
                                            get_selected_non_linears,
                                            get_selected_non_linear_handles,
                                            get_selected_attributes,
                                            get_selected_edges,
                                            get_selected_components,
                                            select_items)


class MayaSceneFacade:
    """
    Class that facilitates access to Maya scene data such as:
    - selected items
    - (add more)
    """
    _instance = None  # Singleton instance

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):
        if not hasattr(self, "_initialized"):  # Prevent re-initialization
            self._initialized = True  # Flag to prevent re-init

    @property
    def scene_joints(self):
        return pm.ls(type='joint')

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
    def selected_item(self):
        selected_items = self.selected_items
        items_amount = len(selected_items)
        if items_amount > 1:
            raise SelectionError(f'Expected only one item selected, got '
                                 f'{items_amount}')
        return selected_items[0]

    @property
    def selected_transforms(self):
        """
        Returns:

        Raises:
            SelectionError: if
        """
        selected_transforms = get_selected_transforms()
        if not selected_transforms:
            raise SelectionError('Please select at least one transform node.')
        return selected_transforms

    @property
    def selected_transform_names(self) -> list[str]:
        return [str(_) for _ in self.selected_transforms]

    @property
    def ordered_selected_transforms(self):
        selected_transforms = get_selected_transforms(ordered_selection=True)
        if not selected_transforms:
            raise SelectionError('Please select at least one transform node.')
        return selected_transforms

    @property
    def selected_deformables(self) -> list[Transform]:
        return get_selected_deformables(ordered_selection=False)

    @property
    def ordered_selected_deformables(self) -> list[Transform]:
        return get_selected_deformables(ordered_selection=True)

    @property
    def selected_controllers(self):
        """
        Returns:
            every transform from the selected_transforms that has:
            - at least one nurbsCurve shape.
            - a name that ends with '_anim'.
        """
        selected_controllers = []
        for transform in self.selected_transforms:
            shapes = transform.getShapes()
            valid_shapes = [shape for shape in shapes if
                            isinstance(shape, NurbsCurve)]
            if all([transform.name().endswith('_anim'), valid_shapes]):
                selected_controllers.append(transform)
        if not selected_controllers:
            raise SelectionError('Please select at least one controller '
                                 'transform.')
        return selected_controllers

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
    def selected_deformable(self) -> Transform:
        try:
            return self.selected_deformables[0]
        except IndexError as e:
            raise NoSelectedDeformableError('Expected deformable item got: '
                                            f'{self.selected_items}.')

    @property
    def selected_deformable_components(self) -> list[MeshVertex]:
        vertices = selection_to_vertex_names()
        # print_list(vertices, 'vertices')
        return pm.ls(vertices)  # endregion

    @staticmethod
    def get_item_of_type(item_type):
        LOGGER.info(f'Getting items of type: {item_type}')
        callback_dict = {
            'deformer': get_selected_deformers,
            'transform': get_selected_transforms,
            'objectSet': get_selected_sets,
            'mesh': get_selected_meshes,
            'nonLinear': get_selected_non_linears,
            'non_linear_handles': get_selected_non_linear_handles,
            'deformable': get_selected_deformables,
            'attribute': get_selected_attributes,
            'edge': get_selected_edges,
            'frame': get_selected_time_range,
            'component': get_selected_components}
        callback = callback_dict.get(item_type, get_selected_items)
        return callback()

    @staticmethod
    def select_items(items):
        select_items(items)


