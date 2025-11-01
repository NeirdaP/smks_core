from typing import OrderedDict, Dict, Union, Callable, TypeVar, List

from qtpy.QtCore import Signal
from qtpy.QtWidgets import QWidget

from smks_core.src.smks_utils.logging import LOGGER


TSignal = TypeVar("TSignal")  # Placeholder for Signal type


def connect_signals_to_slots(
        signals_to_slots: Union[Dict[TSignal, Callable],
        OrderedDict[TSignal, Callable]]):
    for signal, slot in signals_to_slots.items():
        # print(signal, type(signal))
        # print(f'Connecting signal: {signal} to slot: {slot}')
        signal.connect(slot)  # Assuming the Signal has a connect method


def is_custom_attr(attr: str):
    """Function that identifies am instance as a signal from its suffix"""
    return attr.endswith('_changed') or attr.endswith('_clicked')


def connect_child_signals_to_parent_signals(child_widget: QWidget,
                                            parent_widget: QWidget):
    """
    Propagate signal from child to parent such as:
    child_signal.connect(parent_signal.emit)

    Args:
        child_widget: QWidget instance that holds a signal
        parent_widget: QWidget instance that holds an identical signal
    """
    count = 0
    for attr in dir(child_widget):
        if not is_custom_attr(attr):
            continue
        source_attr = getattr(child_widget, attr)
        if isinstance(source_attr, Signal):
            child_signal = source_attr
            parent_signal = getattr(parent_widget, attr)
            child_signal.connect(parent_signal.emit)
            count += 1
    LOGGER.info(f'Connected {count} signals from child: {child_widget} to '
                f'parent: {parent_widget}')


def connect_children_signals_to_parent(children_widgets: List[QWidget],
                                       parent_widget: QWidget):
    for child_widget in children_widgets:
        connect_child_signals_to_parent_signals(child_widget, parent_widget)
