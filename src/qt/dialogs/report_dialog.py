from qtpy.QtWidgets import QVBoxLayout, QLabel, QWidget

from smks_core.src.logging.singletons import LOGGER
from smks_core.src.qt.dialogs.abstract_dialog import AbstractDialog
from smks_core.src.qt.styles.utils import get_style


class ReportDialog(AbstractDialog):
    """
    Report Dialog.
    QDialog Subclass that takes a title and a report list and displays each
    element in the report list in a specific color red for Exceptions, green
    for strings
    """

    def __init__(self, report, title='Report', *args, **kwargs):
        """Constructor.
        :param report: list of either string (success) or exceptions
        """
        super().__init__(*args, **kwargs)
        # self.layout().setContentsMargins(0, 0, 0, 0)

        self.setObjectName('ReportDialog')
        css_style = get_style(q_class=f'QDialog#{self.objectName()}',
                                    bg_color='light yellow',
                                    text_color='dark grey', font='bold')
        self.setStyleSheet(css_style)


        # Title ---------------------------------------------------------------
        title_layout = QVBoxLayout()

        title_label = QLabel(title)
        css_style = get_style(q_class='QLabel',
                                    bg_color='light yellow',
                                    text_color='dark grey',
                                    font='bold')
        title_label.setStyleSheet(css_style)
        title_layout.addWidget(title_label)
        self.layout().addLayout(title_layout)
        # ---------------------------------------------------------------------

        # Report --------------------------------------------------------------
        report_widget = QWidget()
        report_widget.setObjectName('ReportWidget')
        css_style = get_style(q_class=f'QWidget#{report_widget.objectName()}',
                              bg_color='dark grey')
        report_widget.setStyleSheet(css_style)

        report_layout = QVBoxLayout()
        for line in report:
            label = QLabel(str(line))
            if isinstance(line, Exception):
                css_style = get_style(q_class='QLabel', text_color='orange',
                                      font='bold')
            elif isinstance(line, str):
                css_style = get_style(q_class='QLabel', text_color='green',
                                      font='bold')
            else:
                LOGGER.error(f'Unexpected report line of type {type(line)}')
            label.setStyleSheet(css_style)
            report_layout.addWidget(label)

        report_layout.addLayout(self.buttons_layout)
        report_widget.setLayout(report_layout)

        self.layout().addWidget(report_widget)
