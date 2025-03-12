from typing import OrderedDict, Dict, Union, Callable, TypeVar


TSignal = TypeVar("TSignal")  # Placeholder for Signal type

def connect_signals_to_slots(
        signals_to_slots: Union[Dict[TSignal, Callable],
        OrderedDict[TSignal, Callable]]):
    for signal, slot in signals_to_slots.items():
        signal.connect(slot)  # Assuming the Signal has a connect method