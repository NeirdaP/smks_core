from maya import cmds as mc


def open_chunk():
    """
    Open an undo chunk.

    This allows user to undo all the rigging in a single Undo command
    """
    mc.undoInfo(openChunk=True)


def close_chunk():
    """
    Close an undo chunk.

    This allows user to undo all the rigging in a single Undo command
    """
    mc.undoInfo(closeChunk=True)
