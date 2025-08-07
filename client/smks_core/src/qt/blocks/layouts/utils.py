import functools

from qtpy.QtWidgets import QGroupBox, QLayout, QWidget, QHBoxLayout
from qtpy.QtWidgets import QGridLayout, QLabel


def set_last_column_stretch(layout: QGridLayout, last_column_index: int):
    for col in range(last_column_index + 1):
        stretch = col == last_column_index
        layout.setColumnStretch(col, stretch)


def no_column_stretch(func):
    """
    Decorator that expected a QGridLayout returning function and adds an
    extra column to it to make it behave like a QHBoxLayout with addStretch.
    """
    @functools.wraps(func)  # Preserves function metadata
    def wrapper(self, attributes):
        layout = func(self, attributes)  # Call the original method

        col = 0
        for col in range(len(attributes)):
            layout.setColumnStretch(col, 0)

        # add a stretchable empty column
        extra_col = col + 1
        layout.addWidget(QLabel(''), 0, extra_col)
        layout.setColumnStretch(extra_col, 1)

        return layout
    return wrapper

def add_grid_layout(widgets_list):
    grid_layout = QGridLayout()

    row = 0
    for col, (text, item) in enumerate(widgets_list):
        assert isinstance(text, str)
        assert isinstance(item, (QLayout, QWidget))
        stretch = 0
        widget = QGroupBox(text)
        layout = QHBoxLayout()
        layout.setContentsMargins(2, 2, 2, 2)
        widget.setLayout(layout)
        if isinstance(item, QWidget):
            layout.addWidget(item)
        elif isinstance(item, QLayout):
            layout.addLayout(item)
        grid_layout.addWidget(widget, 0, col)
        grid_layout.setColumnStretch(col, stretch)
    # grid_layout.addWidget(QLabel(''), 0, col)

    # add a last column with a stretch
    last_column = col + 1
    grid_layout.addWidget(QWidget(), row, last_column)
    grid_layout.setColumnStretch(last_column, 1)

    return grid_layout
