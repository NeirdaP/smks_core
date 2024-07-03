


def get_related_transform(item: str) -> str:
    """
    Args:
        item:
    return either the transform or the shape (not suitable)
    """
    return item.partition('.')[0]


def get_related_transforms(items: list) -> list:
    return list({get_related_transform(_) for _ in items})
