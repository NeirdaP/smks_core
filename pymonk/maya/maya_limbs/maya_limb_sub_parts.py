from collections import OrderedDict
from typing import Tuple

from smks_core.pymonk.maya.attribute_registry import AttributeRegistry
from smks_core.pymonk.maya.maya_limbs.maya_limb_multi_elements import (
    MayaLimbMultiElements)


class MayaLimbSubParts(MayaLimbMultiElements):
    @property
    def options_table(self) -> OrderedDict:
        return OrderedDict([(AttributeRegistry.FK, self.add_fk),
                            (AttributeRegistry.IK, self.add_ik),
                            (AttributeRegistry.RIBBON, self.add_ribbon),
                            (AttributeRegistry.IK_SPLINE, self.add_ik_spline)])

    @property
    def options(self) -> object:
        return self.options_table.values()

    @property
    def true_options(self) -> dict:
        """
        Returns: dict with only the limb options that are set to True.
        """
        true_options = {key: value for key, value in self.options_table.items()
                        if value is True}
        return true_options

    @property
    def sub_parts(self) -> OrderedDict:
        """
        Return the actual sub parts that emanates from the true_options.
        For instance when Ribbon is True, then both leader and follower
        controllers are to be created which represents two separated types of
        sub parts.
        :return: dict of sub parts, based on true_options.
        :rtype: OrderedDict
        """
        sub_parts = OrderedDict()
        true_options = self.true_options
        for key, value in true_options.items():
            if key in (AttributeRegistry.RIBBON, AttributeRegistry.IK_SPLINE):
                if value:
                    sub_parts[AttributeRegistry.BEND] = self.bend_anims
                    sub_parts[AttributeRegistry.BEND_EXTREME] = (
                        self.bend_extreme_anims)
                    sub_parts[AttributeRegistry.MICRO] = self.micro_anims
            elif key == AttributeRegistry.FK and value:
                sub_parts[key] = self.fk_anims
            elif key == AttributeRegistry.IK and value:
                sub_parts[key] = self.ik_anims
        return sub_parts

    @property
    def guide_sub_parts(self) -> Tuple[str, str]:
        """

        Returns:
            actual sub parts that emanates from the true_options. For instance when Ribbon is True, then both leader and follower
        controllers are to be created which represents two separated types of
        sub parts.
        """
        return 'guides', 'guide_jnts'
