from smks_core.pymonk.limbs.base_limb_extension import BaseLimbExtension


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
            if self.limb.elements.guides:
                guides_amount = max(len(self.limb.elements.guides),
                                   len(self.limb.elements.guide_joints))
                return guides_amount

            # if self.guides:
            #     guides_amount = len(self.guides)
            #     return guides_amount
            return self.limb.attributes.segments
        else:
            options_sum = max(len(self.limb.elements.guide_sub_parts), 1)
            return options_sum

    def get_x_units(self):
        return self.get_axis_units(abs(self.limb.attribute.graph_direction_x))

    def get_y_units(self):
        return self.get_axis_units(abs(self.limb.attribute.graph_direction_y))

    def get_x_guide_units(self):
        return self.get_guide_axis_units(abs(
                self.limb.attribute.graph_direction_x))

    def get_y_guide_units(self):
        return self.get_guide_axis_units(abs(
                self.limb.attribute.graph_direction_y))

    def get_axis_units(self, absolute_graph_direction: int) -> int:
        """
        Args:
            absolute_graph_direction: 1 for graph direction, 0 if not.

        Returns:
            amount of units based on limb settings such as amount of anim
            controllers, guides, or segments.
        """
        assert absolute_graph_direction in (0, 1), (
            f'Expected either 0 or 1 as graph_direction, got: '
            f'{absolute_graph_direction}.')
        if absolute_graph_direction:
            if self.limb.elements.anims:
                anims_amount = max(len(self.limb.elements.fk_anims),
                                   len(self.limb.elements.ik_anims),
                                   len(self.limb.elements.bend_anims),
                                   len(self.limb.elements.bend_extreme_anims),
                                   len(self.limb.elements.micro_anims))
                return anims_amount

            # if self.guides:
            #     guides_amount = len(self.guides)
            #     return guides_amount
            return self.limb.attribute.segments
        else:
            options_sum = max(len(self.limb.elements.sub_parts), 1)
            return options_sum
