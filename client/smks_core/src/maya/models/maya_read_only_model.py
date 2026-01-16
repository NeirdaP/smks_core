# Core - Utils
from smks_core.src.smks_utils.logging import print_list
from smks_core.src.smks_utils.maths import Vector3, ALL_AXES_VEC

# Core - Maya - Nodes
from smks_core.src.maya.core.nodes.dag.shapes.nurbs_curves.presets.utils\
    import SHAPE_PRESETS
from smks_core.src.maya.core.nodes.dag.constants import (
    TYPED_OPTIONAL_TRANSFORMS_TYPES)

# Maya - Naming Conventions
from smks_core.src.maya.naming_conventions.constants import (
    NAMING_CONVENTION_NAMES)
from smks_core.src.maya.naming_conventions.enums import NamingConventionName
from smks_core.src.maya.naming_conventions.utils import get_convention
from smks_core.src.maya.core.nodes.dag.shapes.constants import (
    TYPED_OPTIONAL_SHAPE_TYPES)

from smks_core.src.maya.rigging.constants import RIG_MODE_INDEX

# Local
from ._maya_private_attributes_model import MayaPrivateAttributesModel


class MayaReadOnlyModel(MayaPrivateAttributesModel):
    """
    Concern: Hold Every property necessary to expose publicly the
    private attributes from MayaModelAttributes class.
    Instantiate this class if you need a read-only Model.
    """
    @property
    def rig_mode(self):
        return self._rig_mode

    @property
    def scale_vec(self) -> Vector3:
        return Vector3(*(self._scale,) * 3)

    @property
    def ui_naming_convention(self):
        """
        Returns:
            Naming convention instance based on the current value set in
            self.naming_convention_name.
        """
        name = self._ui_naming_convention_name
        if isinstance(name, NamingConventionName):
            name = name.value
        return get_convention(name)

    @property
    def check_export_items(self):
        """Check Export Items."""
        return self._check_export_items

    @property
    def transform_type(self):
        return self._transform_type

    @property
    def shape_type(self):
        return self._shape_type

    @property
    def shape_preset(self):
        return self._shape_preset

    @property
    def aim_axis(self):
        return self._aim_axis

    @property
    def up_axis(self):
        return self._up_axis

    @property
    def ui_naming_convention_name(self):
        return self._ui_naming_convention_name

    @property
    def transform_type_index(self):
        return TYPED_OPTIONAL_TRANSFORMS_TYPES.index(self._transform_type)

    @property
    def shape_type_index(self):
        return TYPED_OPTIONAL_SHAPE_TYPES.index(self._shape_type)

    @property
    def shape_preset_index(self):
        return SHAPE_PRESETS.index(self._shape_preset.value)

    @property
    def aim_axis_index(self):
        return ALL_AXES_VEC.index(self.aim_axis)

    @property
    def up_axis_index(self):
        return ALL_AXES_VEC.index(self.up_axis)

    @property
    def rig_mode_index(self):
        return RIG_MODE_INDEX[self._rig_mode]

    @property
    def ui_naming_convention_name_index(self):
        return NAMING_CONVENTION_NAMES.index(self._ui_naming_convention_name)

    @property
    def mirror_plane_index(self):
        return self._mirror_plane_index

    @property
    def replace_shape(self):
        return self._replace_shape

    @property
    def auto_color(self):
        return self._auto_color

    @property
    def auto_up_axis(self):
        return self._auto_up_axis

    @property
    def add_nulls(self):
        return self._add_nulls

    @property
    def cancel_null(self):
        return self._cancel_null

    @property
    def scale(self):
        return self._scale

    @property
    def joints_amount(self):
        return self._joints_amount

    @property
    def up_object(self):
        return self._up_object

    @property
    def joints_radius(self):
        return self._joints_radius

    @property
    def right_to_left_axis(self):
        return self._right_to_left_axis

    @property
    def auto_skin(self):
        return self._auto_skin

    @property
    def auto_rig(self):
        return self._auto_rig

    @property
    def ref_position_item(self):
        return self._ref_position_item

    @property
    def rivet_suffix(self):
        return self._rivet_suffix

    @property
    def edges(self):
        return self._edges

    @property
    def auto_scale(self):
        return self._auto_scale

    @property
    def loops(self):
        print_list(self._loops, 'self._loops')
        return self._loops

    @property
    def ups(self):
        print_list(self._ups, 'self._ups')
        return self._ups

    @property
    def loops_select_index(self):
        return self._loops_select_index

    @property
    def ups_select_index(self):
        return self._ups_select_index

    @property
    def auto_show_local_axes(self):
        return self._auto_show_local_axes

    @property
    def auto_orient(self):
        return self._auto_orient

    @property
    def auto_parent(self):
        return self._auto_parent

    @property
    def mirror_plane(self):
        return self._mirror_plane

    @property
    def outliner_color_state(self):
        return self._outliner_color_state

    @property
    def non_linear_deform_handle(self):
        return self._non_linear_deform_handle

    @property
    def non_linear_attribute_holder_proxy(self):
        return self._non_linear_attribute_holder_proxy

    @property
    def items_to_snap(self):
        return self._items_to_snap
