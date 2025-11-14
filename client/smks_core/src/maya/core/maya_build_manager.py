"""Maya Abstract Class."""
from maya import cmds


class MayaBuildManager:
    """MayaFeature Class."""

    # Decorators
    def suspend_selection(func):
        """Suspend Maya current selection while running the given function."""
        selected_items = cmds.ls(sl=True)
        cmds.select(clear=True)
        try:
            return func
        finally:
            cmds.select(selected_items, replace=True)

    def make_undoable(func):
        """Make the given function undoable in Maya."""
        cmds.undoInfo(openChunk=True)
        try:
            return func
        finally:
            cmds.undoInfo(closeChunk=True)

    @staticmethod
    def _get_short_name(item):
        """Return item's short name."""
        return item.split('|')[-1]

    @classmethod
    def _get_long_name(cls, item):
        """Return given item's long name."""
        item_short = cls._get_short_name(item)
        listed_items = cmds.ls(item_short, long=True)
        if not listed_items:
            raise RuntimeError('No object matches name {}'.format(item))
        if len(listed_items) > 1:
            raise RuntimeError(
                'More than one object matches name  {}'.format(item))
        return listed_items[0]
