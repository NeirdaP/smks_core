"""Animation Ui Module."""

# Core - Models
from smks_core.src.models.extendable_model import ExtendableModel


class AnimationUiModel(ExtendableModel):
    """Animation UI Model."""

    def __init__(self):
        """Constructor."""
        super().__init__()

        self.select_mode = 0
        self.allow_inter_frames = False
        self.old_frame = 1
        self.new_frame = 1
