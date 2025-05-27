from collections import OrderedDict
from typing import Tuple

from smks_core.src.pymonk.core.maya.limbs.attributes.limb_attributes import (
    LimbAttribute)
from smks_core.src.pymonk.core.maya.maya_limbs.maya_limb_multi_elements import(
    MayaLimbMultiElements)


class MayaLimbSubParts(MayaLimbMultiElements):
    @property
    def options_table(self) -> OrderedDict:
        return OrderedDict([(LimbAttribute.FK, self.add_fk),
                            (LimbAttribute.IK, self.add_ik),
                            (LimbAttribute.RIBBON, self.add_ribbon),
                            (LimbAttribute.IK_SPLINE, self.add_ik_spline)])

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
        Returns:
            OrderedDict for actual sub parts that emanates from the
            true_options.
            For instance when Ribbon is True, then both leader and follower
            controllers are to be created which represents two separated rigging
            of sub parts.
        """
        sub_parts = OrderedDict()
        true_options = self.true_options
        for key, value in true_options.items():
            if key in (LimbAttribute.RIBBON, LimbAttribute.IK_SPLINE):
                if value:
                    sub_parts[LimbAttribute.BEND] = self.bend_anims
                    sub_parts[LimbAttribute.BEND_EXTREME] = (
                        self.bend_extreme_anims)
                    sub_parts[LimbAttribute.MICRO] = self.micro_anims
            elif key == LimbAttribute.FK and value:
                sub_parts[key] = self.fk_anims
            elif key == LimbAttribute.IK and value:
                sub_parts[key] = self.ik_anims
        return sub_parts

    @property
    def guide_sub_parts(self) -> Tuple[str, str]:
        """

        Returns:
            actual sub parts that emanates from the true_options. For instance
            when Ribbon is True, then both leader and follower
        controllers are to be created which represents two separated rigging of
        sub parts.
        """
        return 'guides', 'guide_jnts'
