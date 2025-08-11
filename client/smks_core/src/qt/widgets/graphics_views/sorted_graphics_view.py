from smks_core.src.qt.widgets.graphics_items.sortable_graphics_item import (
    SortableGraphicsItem)
from smks_core.src.qt.widgets.graphics_items.sortable_graphics_pixmap_item\
    import SortableGraphicsPixmapItem
from smks_core.src.qt.widgets.graphics_views.smart_graphics_view import (
    SmartGraphicsView)


class SortedGraphicsView(SmartGraphicsView):
    """Custom graphics View with draw_landmarks method included."""

    @property
    def sorted_selected_items(self):
        selected_items = self.scene().selectedItems()
        sorted_items_dict = {}
        for item in selected_items:
            item_type = type(item)
            if issubclass(item_type, (SortableGraphicsItem,
                                      SortableGraphicsPixmapItem)):
                sorted_items_dict[item.timestamp] = item
            else:
                raise TypeError(f'type(item) {item_type} is not a sub type of '
                                f'SortableGraphicsItem and cannot be ordered.')

        last_item = None
        sorted_selected_items = []
        for time in sorted(sorted_items_dict.keys()):
            item = sorted_items_dict.get(time)
            if time:
                sorted_selected_items.append(item)
            else:
                last_item = item
        if last_item:
            sorted_selected_items.append(last_item)

        return sorted_selected_items
