from smks_core.src.qt.widgets.buttons.round_buttons import (GreenButton,
                                                            RedButton)


class YesButton(GreenButton):
    def __init__(self, icon=None, icon_color=None, text='Yes', signal=None,
                 callback=None, parent=None):
        super().__init__(icon=icon, icon_color=icon_color, text=text,
                         signal=signal, callback=callback, parent=parent)


class NoButton(RedButton):
    def __init__(self, icon=None, icon_color=None, text='No', signal=None,
                 callback=None, parent=None):
        super().__init__(icon=icon, icon_color=icon_color, text=text,
                         signal=signal, callback=callback, parent=parent)


class OkButton(GreenButton):
    def __init__(self, icon=None, icon_color=None, text='Ok', signal=None,
                 callback=None, parent=None):
        super().__init__(icon=icon, icon_color=icon_color, text=text,
                         signal=signal, callback=callback, parent=parent)


class CancelButton(RedButton):
    def __init__(self, icon=None, icon_color=None, text='Cancel', signal=None,
                 callback=None, parent=None):
        super().__init__(icon=icon, icon_color=icon_color, text=text,
                         signal=signal, callback=callback, parent=parent)
