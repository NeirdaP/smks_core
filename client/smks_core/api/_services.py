def _exported_names(*objects):
    """
    __all__ is built dynamically so IDE refactors keep it in sync with imports.
    It falls back to repr(name) if an object lacks a __name__ attribute.
    """
    exported = []
    for obj in objects:
        try:
            exported.append(obj.__name__)
        except AttributeError:
            # Fallback for constants or non-callables
            exported.append(str(obj))
    return exported
