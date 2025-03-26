from typing import OrderedDict, Dict, Union, Callable, TypeVar

from PySide2.QtCore import Signal
from qtpy.QtWidgets import QWidget

from smks_core.src.logging import LOGGER

TSignal = TypeVar("TSignal")  # Placeholder for Signal type


def connect_signals_to_slots(
        signals_to_slots: Union[Dict[TSignal, Callable],
        OrderedDict[TSignal, Callable]]):
    for signal, slot in signals_to_slots.items():
        signal.connect(slot)  # Assuming the Signal has a connect method

def is_custom_attr(attr: str):
    return attr.endswith('_changed') or attr.endswith('_clicked')

def connect_signals_to_signals(source_widget: QWidget,
                               destination_widget: QWidget):
    """
    Connect every signal found from source_widget so that identically named
    signal on destination widget is emitted.
    Args:
        source_widget:
        destination_widget:

    Returns:

    """
    for attr in dir(source_widget):
        if not is_custom_attr(attr):
            continue
        source_attr = getattr(source_widget, attr)
        if isinstance(source_attr, Signal):
            source_signal = source_attr
            destination_signal = getattr(destination_widget, attr)
            source_signal.connect(destination_signal.emit)

        # if attr.endswith("_changed") or attr.endswith(
        #         "_clicked"):  # Adjust as needed
        #     child_signal = getattr(source_widget, attr)
        #     if callable(child_signal):  # Ensures it's a signal
        #         parent_signal = getattr(destination_widget, attr, None)
        #         if parent_signal:
