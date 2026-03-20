from maya import cmds


def display_selection_afterwards(func):
    """Decorator that allows undoing any given function in a single undo."""
    def inner(*args, **kwargs):
        result = None
        try:
            result = func(*args, **kwargs)
        except Exception as e:
            import traceback
            # LOGGER.warning(str(e))
            traceback.print_exc()
            raise
        finally:
            _display_selection()
        # LOGGER.debug('result {}'.format(result))
        return result
    inner.__name__ = func.__name__
    inner.__doc__ = func.__doc__
    return inner


# region Private Methods
def _display_selection():
    cmds.headsUpMessage(f"Selected {len(cmds.ls(sl=True))} controllers",
                        time=2)
# endregion
