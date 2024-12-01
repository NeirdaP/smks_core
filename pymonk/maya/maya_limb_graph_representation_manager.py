from smks_core.pymonk.limbs.base_limb_extension import BaseLimbExtension


class MayaLimbGraphRepresentationManager(BaseLimbExtension):
    def __init__(self, limb):
        super().__init__(limb)

    def get_x_units(self):
        return self.limb.elements.get_axis_units(abs(
                self.limb.attribute.graph_direction_x))

    def get_y_units(self):
        return self.limb.elements.get_axis_units(
                abs(self.limb.attribute.graph_direction_y))

    def get_x_guide_units(self):
        return self.limb.elements.get_guide_axis_units(abs(
                self.limb.attribute.graph_direction_x))

    def get_y_guide_units(self):
        return self.limb.elements.get_guide_axis_units(abs(
                self.limb.attribute.graph_direction_y))
