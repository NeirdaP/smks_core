from maya import cmds


def view_fit(items: list[str]):
    cmds.select(items, replace=True)
    cmds.viewFit()
    cmds.select(clear=True)


def get_viewport_visiblity(items: list[str], mode=0):
    """Return items' viewport visibility."""
    visible_items = []
    invisible_items = []
    invisible_ancestors = []

    for item in items:
        long_name = cmds.ls(item, long=True)[0]
        visible = cmds.getAttr(f'{long_name}.v')
        if cmds.objectType(item) == 'joint':
            if cmds.getAttr(f"{item}.drawStyle"):
                visible = False
        if visible:
            ancestors = long_name.split('|')
            if ancestors:
                for ancestor in ancestors:
                    if ancestor in invisible_ancestors:
                        visible = False
                        if item not in invisible_items:
                            invisible_items.append(item)
                    else:
                        if cmds.objExists(ancestor):
                            attr = f'{ancestor}.v'
                            if not cmds.getAttr(attr):
                                visible = False
                                if ancestor not in invisible_ancestors:
                                    invisible_ancestors.append(ancestor)

        if visible:
            if item not in visible_items:
                visible_items.append(item)
        else:
            if item not in invisible_items:
                invisible_items.append(item)

    if mode == 0:
        return visible_items
    elif mode == 1:
        return invisible_items
    elif mode == 2:
        return invisible_ancestors
