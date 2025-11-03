from maya import cmds


def view_fit(items: list[str]):
    cmds.select(items, replace=True)
    cmds.viewFit()
    cmds.select(clear=True)
