from __future__ import annotations

# Standard Libraries
from collections import OrderedDict


# Core - Naming Conventions
from smks_core.src.smks_utils.linguistics.naming_conventions import (
    EmptyNameError, NamingConvention)
from smks_core.src.smks_utils.linguistics import SideName

# Core - Maya
from smks_core.src.maya.core.nodes.dag.shapes.enums import MayaShapeType
from smks_core.src.maya.core.nodes.dg.enums import RigDgType
from smks_core.src.maya.core.nodes.enums import MayaNode
from smks_core.src.maya.core.nodes.naming.exceptions import MayaNameError
from smks_core.src.maya.core.nodes.rigging_enums import RigDagType
from smks_core.src.maya.core.nodes.type_utils import get_shape_type


# Constant
SHAPE_SUFFIX = "Shape"


class CoreElement:
    """
    Enum listing core elements (especially for special_core_names property)
    """
    RIG_ROOT = 'rig_root'
    ASSET = 'asset'
    FIRST_CTRL = 'first_controller'
    SECOND_CTRL = 'second_controller'
    THIRD_CTRL = 'third_controller'


class MayaNamingConvention(NamingConvention):

    def get_first_controller_name(self) -> str:
        core_name = self.special_core_names.get(CoreElement.FIRST_CTRL)
        return core_name

    def get_second_controller_name(self) -> str:
        core_name = self.special_core_names.get(CoreElement.SECOND_CTRL)
        return core_name

    def get_third_controller_name(self) -> str:
        core_name = self.special_core_names.get(CoreElement.THIRD_CTRL)
        return core_name

    def get_core_controllers(self) -> OrderedDict:
        """
        Returns:
            OrderedDict of main controllers, use CoreElement enum as keys
        """
        controllers = OrderedDict()
        for key, value in list(self.special_core_names.items()):
            controllers[key] = self.compute_name(
                    core_name=value, item_type=RigDagType.ANIM_CONTROLLER,
                    side=SideName.CENTER, extra_part=None)
        return controllers

    def get_item_type_particle(self,
            item_type: MayaNode | RigDagType | RigDgType) -> str:
        resolved_type = self.types.get(item_type.value)
        if resolved_type is None:
            # Fallback to shape type instead.
            shape_type = get_shape_type(item_type)
            resolved_type = self.types.get(shape_type.value)
        return resolved_type

    def _get_attr_type_particle(self, attr_type: str) -> str:
        return self.attributes[attr_type]

    def _get_set_type_particle(self, set_type: str):
        return self.sets[set_type]

    def compute_name(self, core_name: str,
                     item_type: MayaNode | RigDagType | RigDgType,
                     side: SideName = None, extra_part: str = None) -> str:
        """
        Args:
            core_name:
            item_type:
            side:
            extra_part:

        Returns:
            result name
        """
        assert isinstance(core_name, str), f"Expected str, got: {core_name=}."

        if extra_part:
            assert isinstance(extra_part, str)

        core_name = self._get_special_core_name(core_name)
        side_particle = self._get_side_particle(side)
        type_particle = self.get_item_type_particle(item_type)
        try:
            side = self.get_side_from_name(core_name)
        except EmptyNameError:
            side = 'center'
        side_prefix = f'{side}_'
        if core_name.startswith(side_prefix):
            core_name = core_name.replace(side_prefix, '')

        shape_suffix = SHAPE_SUFFIX if item_type in MayaShapeType else ""

        # Join all non-empty particles with and underscore to compute name.
        name = '_'.join([_ for _ in (side_particle,
                                     core_name,
                                     extra_part,
                                     type_particle,
                                     shape_suffix
                                     ) if _])
        if name[0].isdigit():
            raise MayaNameError(f"{name=} is invalid. A Maya node name cannot "
                                f"start with a digit.")
        return name

    def get_rf_attributes(self):
        return [self.attributes.get(_) for _ in self.attributes
                if _.startswith('rf_')]
