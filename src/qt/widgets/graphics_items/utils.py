from qtpy.QtWidgets import QGraphicsItem


def get_graphics_item_active_flags(item: QGraphicsItem):
    """
    Returns:
        A list of active flags for given item
    """
    flags = item.flags()
    # List of possible flags
    all_flags = [QGraphicsItem.ItemIsMovable, QGraphicsItem.ItemIsSelectable,
                 QGraphicsItem.ItemIsFocusable, QGraphicsItem.ItemClipsToShape,
                 QGraphicsItem.ItemClipsChildrenToShape,
                 QGraphicsItem.ItemIgnoresTransformations,
                 QGraphicsItem.ItemIgnoresParentOpacity,
                 QGraphicsItem.ItemDoesntPropagateOpacityToChildren,
                 QGraphicsItem.ItemStacksBehindParent,
                 QGraphicsItem.ItemUsesExtendedStyleOption,
                 QGraphicsItem.ItemHasNoContents,
                 QGraphicsItem.ItemSendsGeometryChanges,
                 QGraphicsItem.ItemAcceptsInputMethod,
                 QGraphicsItem.ItemNegativeZStacksBehindParent,
                 QGraphicsItem.ItemIsPanel, QGraphicsItem.ItemIsFocusScope,
                 QGraphicsItem.ItemSendsScenePositionChanges,
                 QGraphicsItem.ItemStopsClickFocusPropagation,
                 QGraphicsItem.ItemStopsFocusHandling]

    # Check which flags are set
    return [flag for flag in all_flags if flags & flag]
