import pprint

from smks_core.api.attributes_tool._attributes_model import AttributesModel
from smks_core.src.logging.constants import SPACE
from smks_core.src.logging.singletons import LOGGER
from smks_core.src.maya.animation.pymel import reset_items_attrs
from smks_core.src.maya.nodes.attributes.add import add_attr
from smks_core.src.maya.nodes.attributes.get.pymel import get_default_value
from smks_core.src.maya.nodes.attributes.reset import (
    get_stored_reset_attr_data)
from smks_core.src.maya.nodes.attributes.set.pymel import set_default_value
from smks_core.src.maya.nodes.deformers.tools import report_deformer_attributes

from smks_core.src.maya.pymel_scene import (get_selected_transforms,
                                            get_selected_attributes)
from smks_core.src.maya.rigging.attributes.vray import get_vray_attr_value
from smks_core.src.maya.rigging.reset_attributes import (
    store_items_reset_attr_data)
from smks_core.src.pipe.constants import VRAY_ATTR
from smks_core.src.python.maths.constants import AXES
from smks_core.src.maya.rigging.attributes.reverse import reverse_attributes
from smks_core.src.python.observer_pattern import connect_signals_to_slots

from smks_core.src.qt.decorators import show_error_dialog
from smks_core.src.qt.dialogs.attributes_maya_widget import (
    AttributesMayaWidget)
from smks_core.src.qt.dialogs.info_dialog import InfoDialog
from smks_core.src.qt.dialogs.input_dialogs.name_input_dialog import (
    NameInputDialog)


class AttributesController:

    def __init__(self, model: AttributesModel, view: AttributesMayaWidget):
        self._model = model
        self._view = view

        signals_to_slots = {
            view.add_separator_attribute_clicked: self.add_separator_attribute,
            view.reset_attr_clicked: self.reset_attributes,
            view.non_linear_deform_handle_changed:
                model.set_non_linear_deform_handle,
            view.non_linear_attribute_holder_proxy_changed:
                model.set_non_linear_attribute_holder_proxy,
            view.report_deformer_attributes_clicked:
                self.report_deformer_attributes,
            view.report_blendshape_attributes_clicked:
                self.report_blendshape_attributes,
        }
        connect_signals_to_slots(signals_to_slots)

    @property
    def model(self):
        return self._model

    @property
    def view(self) -> AttributesMayaWidget:
        return self._view

    @property
    def source_attr(self):
        return self.model.source_attr

    @property
    def dest_attr(self):
        return self.model.dest_attr

    @property
    def deformer(self):
        return self.model.deformer

    @property
    def dest_item(self):
        return self.model.dest_item

    @property
    def selected_transforms(self):
        transforms = get_selected_transforms()
        if not transforms:
            raise RuntimeError('Please select at least one transform first.')
        return transforms

    @property
    def selected_attrs(self):
        return get_selected_attributes()

    def run(self):
        self._view.show()

    def set_default_value(self):
        """Set Default Value."""
        for attr in self.selected_attrs:
            set_default_value(attr, attr.get())

    def get_default_value(self):
        """Set Default Value."""
        dv_dict = {}
        for attr in self.selected_attrs:
            dv_dict[attr] = get_default_value(attr, attr.get())
        pprint.pprint(dv_dict)
        return dv_dict

    def get_attribute_variations(self):
        """Get Attribute Variations over time."""
        raise RuntimeError('Not implemented yet.')

    def blend_attributes(self):
        """
        Blend Attributes.

        Drive destination attribute so that its value is 1 - source's value.
        """
        # raise RuntimeError('Not implemented yet.')
        reverse_attributes(self.source_attr, self.dest_attr)

    def report_deformer_attributes(self):
        """Report Deformer Attributes."""
        report_deformer_attributes(handle_transform=self.deformer,
                                   leader_transform=self.dest_item)

    def report_blendshape_attributes(self):
        """Report Blendshape Attributes."""
        raise RuntimeError('Not implemented yet.')

    def _query_name(self):
        """Ask User to Provide System Base Name."""
        my_instance = NameInputDialog(text_value='', parent=self)
        if my_instance.exec_():
            name = my_instance.textValue()
            return name

    @show_error_dialog
    def add_separator_attribute(self):
        if self.selected_transforms:
            name = self._query_name()
            for item in self.selected_transforms:
                add_attr(item, 'separator', name)

    @show_error_dialog
    def _update_vray_user_attribute(self):
        """
        Create a new vrayUserAttributes, or update its value for selected items
        """
        for transform in self.selected_transforms:
            update_vray_attr_from_asset(transform)

    @show_error_dialog
    def _get_vray_user_attribute(self):
        """Shows the value of select items' vrayUserAttributes."""
        message = []
        space = ' ' * 8
        for transform in self.selected_transforms:
            message.append(f'- {transform}.{VRAY_ATTR}:\n{space}'
                           f'{get_vray_attr_value(transform)}')
        info_dialog = InfoDialog('\n'.join(message))
        info_dialog.exec_()


    @property
    def selected_transforms(self):
        return get_selected_transforms()

    @property
    def reset_translates(self):
        if self.t_checkbox.isChecked():
            return None
        else:
            return [channel + axis for axis in AXES
                    for channel in ['t', 'Translate']]

    @property
    def reset_rotates(self):
        if self.r_checkbox.isChecked():
            return None
        else:
            return [channel + axis for axis in AXES
                    for channel in ['r', 'Rotate']]

    @property
    def reset_scales(self):
        if self.s_checkbox.isChecked():
            return None
        else:
            return [channel + axis for axis in AXES
                    for channel in ['s', 'Scale']]

    @property
    def reset_custom_attributes(self):
        if self.user_defined_checkbox.isChecked():
            return None
        else:
            True

    @property
    def _ignored_channels(self):
        # xforms = self.model.ignored_xforms
        # axes = 'xyz'

        # xforms_short = [xform + axis for axis in axes for xform in xforms]
        # xforms_long = [
        #     XFORMS_DICT.get(xform) + axis.capitalize()
        #     for axis in axes for xform in xforms]
        # ['t', 'r', 's', 'Translate', 'Rotate', 'Scale', 'Custom_Attributes']
        # return xforms_short + xforms_long
        ignored_channels = []
        for _ in (
                self.reset_translates, self.reset_rotates, self.reset_scales,
                self.reset_custom_attributes):
            if _:
                ignored_channels.extend(_)
        LOGGER.info('ignored_channels: {}'.format(ignored_channels))
        return ignored_channels

    def reset_attributes(self):
        reset_items_attrs(self.selected_transforms, self._ignored_channels)

    @show_error_dialog
    def store_reset_data(self):
        """Store reset data values."""
        LOGGER.debug('self.selected_transforms: {}'.format(
            self.selected_transforms))
        store_items_reset_attr_data(self.selected_transforms)

    @show_error_dialog
    def query_reset_data(self):
        """Query reset data stored on selected items."""
        for item in self.selected_transforms:
            reset_attrs_data = get_stored_reset_attr_data(f'{item}')
            message = ''
            if reset_attrs_data:
                for key, value in sorted(reset_attrs_data.items()):
                    line = f'{SPACE}{key}: {value}'
                    message += f'\n{line}'
                    LOGGER.info(line)
            info_dialog = InfoDialog(message)
            info_dialog.exec_()
