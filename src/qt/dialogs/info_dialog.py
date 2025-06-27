from smks_core.src.qt.dialogs.rounded_info_dialog import RoundedInfoDialog
from smks_core.src.qt.styles.utils import get_style


class InfoDialog(RoundedInfoDialog):
    """Error Dialog."""

    def __init__(self, message, center=False):
        """Constructor."""
        super().__init__(message, center=center)

        self.setObjectName('InfoDialog')
        css_style = get_style(q_class=f'QDialog#{self.objectName()}',
                              bg_color='light yellow', text_color='dark grey',
                              font='bold')
        self.setStyleSheet(css_style)
