"""Extendable Model."""


class ExtendableModel(object):
    """Extendable Model."""

    def __init__(self):
        """Constructor."""
        super().__init__()

    def extend_model(self, new_model):
        """Extend Model."""
        # for key, value in new_model.__dict__.iteritems():
        for key, value in iter(list(new_model.__dict__.items())):
            # if key not in self.__dict__.iterkeys():
            if key not in iter(self.__dict__):
                self.__dict__[key] = value
        return True
