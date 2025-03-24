from smks_core.src.pymonk.core.limbs.base_limb_extension import BaseLimbExtension
from smks_core.src.python.maths.vectors.data_formats import Vector2


class MayaLimbGraphRepresentationManager(BaseLimbExtension):
    def __init__(self, limb):
        super().__init__(limb)

    def get_guide_axis_units(self, absolute_graph_direction):
        """
        :param absolute_graph_direction: 1 for graph direction, 0 if not.
        :type absolute_graph_direction: int
        :return: amount of units based on limb settings such as amount of anim
        controllers, guides, or segments.
        :rtype: int
        """
        assert absolute_graph_direction in (0, 1), (
            f'Expected either 0 or 1 as graph_direction, got: '
            f'{absolute_graph_direction}.')
        if absolute_graph_direction:
            if self.limb.guides:
                guides_amount = max(len(self.limb.guides),
                                   len(self.limb.guide_joints))
                return guides_amount

            # if self.guides:
            #     guides_amount = len(self.guides)
            #     return guides_amount
            return self.limb.segments
        else:
            options_sum = max(len(self.limb.guide_sub_parts), 1)
            return options_sum

    def get_x_units(self) -> int:
        return self.get_axis_units(abs(self.limb.graph_direction.x))

    def get_y_units(self) -> int:
        return self.get_axis_units(abs(self.limb.graph_direction.y))

    def get_units(self) -> Vector2:
        return Vector2(self.get_x_units(), self.get_y_units())

    def get_x_guide_units(self):
        return self.get_guide_axis_units(abs(self.limb.graph_direction.x))

    def get_y_guide_units(self):
        return self.get_guide_axis_units(abs(self.limb.graph_direction.y))

    def get_guide_units(self):
        return Vector2(self.get_x_guide_units(), self.get_y_guide_units())

    def get_axis_units(self, absolute_graph_direction: int) -> int:
        """
        Args:
            absolute_graph_direction: 1 for graph direction, 0 if not.

        Returns:
            amount of units based on limb settings such as amount of anim
            controllers, guides, or segments.
        """
        if not absolute_graph_direction in (0, 1):
            raise ValueError(f'Expected either 0 or 1 as graph_direction, '
                             f'got: {absolute_graph_direction}.')
        if absolute_graph_direction:
            if self.limb.anims:
                anims_amount = max(len(self.limb.fk_anims),
                                   len(self.limb.ik_anims),
                                   len(self.limb.bend_anims),
                                   len(self.limb.bend_extreme_anims),
                                   len(self.limb.micro_anims))
                return anims_amount

            # if self.guides:
            #     guides_amount = len(self.guides)
            #     return guides_amount
            return self.limb.segments
        else:
            options_sum = max(len(self.limb.sub_parts), 1)
            return options_sum
