import sys

from maya import cmds

from smks_core.src.smks_utils.python.object_types import check_type


def mPrint(message):
    sys.stdout.write(message + '\n')


def display_hud_message(message_text: str, time: float=3.0):
    """Display given message as a HeadsUp Message."""
    check_type(message_text, str, 'message_text')
    cmds.headsUpMessage(message_text, time=time)
