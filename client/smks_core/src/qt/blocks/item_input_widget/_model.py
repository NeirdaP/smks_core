from __future__ import annotations

from pymel.core import PyNode

from smks_core.src.exceptions import SelectionError
from smks_core.src.maya.core.nodes.type_utils import validate_maya_node_type

# Core - Utils
from smks_core.src.smks_utils.python import check_type, get_list_as_string
from smks_core.src.smks_utils.linguistics import plural
from smks_core.src.smks_utils.logging import LOGGER, get_

# Core - Maya
from smks_core.src.maya.core.nodes.dag.transforms.enums import MayaXform

# Core - Pymel
from smks_core.src.pymel.core.nodes.dag.xforms import PM_TRANSFORM_TYPES
from smks_core.src.pymel.core.nodes.selection import (get_selected_attributes,
                                            get_selected_items_of_shape_type,
                                            get_selected_items_of_type)

class _ItemInputWidgetModel:
    def __init__(self, multi=False):
        self._instances = None
        self._transform_type: MayaXform = MayaXform.TRANSFORM
        self._shape_type = None
        self._attribute_type = None
        self._multi = multi
        self._icon_name = 'select'

    # region Properties
    @property
    def instances(self) -> list[PyNode]:
        return self._instances

    @property
    def instance(self):
        amount = len(self._instances)
        if amount < 1:
            return None
        elif amount > 1:
            raise ValueError(f'Expected only 1 instance, got: {amount}')
        return self._instances[0]

    @property
    def icon_name(self):
        return self._icon_name

    @property
    def transform_type(self)\
            -> MayaXform | list[MayaXform] | tuple[MayaXform, ...]:
        transform_type = self._transform_type
        LOGGER.info(f"{transform_type}")
        return transform_type

    @property
    def shape_type(self):
        return self._shape_type

    @property
    def attribute_type(self):
        return self._attribute_type

    @property
    def multi(self):
        return self._multi

    @property
    def text(self):
        return self._get_text_from_instances(self.instances)

    @property
    def tooltip(self):
        return self._get_tooltip_from_instances(self.instances)

    @property
    def button_tooltip(self) -> str:
        _plural = 's' * (self.multi is True)
        return f'Get selected item{_plural} of type: {self.transform_type}.'
    # endregion

    # region Static Methods
    @staticmethod
    def _get_instances_names(instances: list[PyNode]):
        return [str(_) for _ in instances]
    # endregion

    # region Public Method
    def set_transform_type(
            self,
            transform_type: MayaXform | tuple[MayaXform, ...] |
            list[MayaXform]):
        LOGGER.info(f"Setting transform_type: {transform_type=}...")
        validate_maya_node_type(transform_type)
        self._transform_type = transform_type

    def set_shape_type(self, shape_type: str):
        self._shape_type = shape_type

    def set_attribute_type(self, attribute_type: bool):
        check_type(attribute_type, bool, 'attribute_type')
        self._attribute_type = attribute_type

    def set_icon_name(self, name: str):
        self._icon_name = name

    def update_instances_from_selection(self):
        instances = self._get_instances_from_selection()
        self._check_instances(instances)
        self._instances = instances
        LOGGER.info(f'self.instances: {self.instances}')
    # endregion

    # region Private Methods
    def _get_instances_from_selection(self):
        transform_type = self.transform_type
        shape_type = self.shape_type
        attribute_type = self.attribute_type
        LOGGER.info(f'Getting selected items of:')
        LOGGER.info(f'{get_(1)}{transform_type=}...')
        LOGGER.info(f'{get_(1)}{shape_type=}...')
        LOGGER.info(f'{get_(1)}{attribute_type=}...')

        if attribute_type:
            instances = get_selected_attributes()
        elif shape_type:
            instances = get_selected_items_of_shape_type(shape_type)
        else:
            instances = get_selected_items_of_type(transform_type)
        LOGGER.info(f'Returning instances: {instances}')
        return instances

    def _check_instances(self, instances):
        if self.multi and len(instances) != 1:
            raise SelectionError(f'Expected exactly one item for a non-multi '
                                 f'holder, got: {instances}.')

    def _get_single_instance_from_instances(self, instances):
        if self.multi:
            raise AttributeError('Single item should not be called from a '
                                 'multi holder')
        if isinstance(instances, (list, tuple)):
            LOGGER.warning(f'instances is of type {type(instances)} '
                           f'but self.multi is {self.multi}')
            try:
                return instances[0]
            except Exception as e:
                LOGGER.warning(f'{str(e)}. Returning None')
                return None
        elif type(instances) in PM_TRANSFORM_TYPES:
            return instances
        elif type(instances) is float:
            return instances
        else:
            return None

    def _get_tooltip_from_instances(self, instances) -> str:
        if not instances:
            return f'Load selected {self.transform_type}'
        if self.multi:
            instances_names = self._get_instances_names(instances)
            return get_list_as_string(instances_names)
        elif type(instances) in (list, tuple):
            return str(instances[0])
        elif type(self._get_single_instance_from_instances(instances)) is float:
            return str(instances)
        else:
            for transform_type in PM_TRANSFORM_TYPES:
                if isinstance(instances, transform_type):
                    return str(instances)
            raise TypeError('Unable to determine type properly')

    def _get_text_from_instances(self, instances: list[PyNode]):
        if self.multi:
            item_type = validate_maya_node_type(self.transform_type)
            _plural = plural(instances, singular_noun=item_type)
            return f'{len(instances)} {item_type}{_plural}'
        else:
            instance = self._get_single_instance_from_instances(instances)
            return str(instance)
    # endregion
