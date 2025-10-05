

class ShadersToolModel:
    def __init__(self):
        self._shaders = []

    @property
    def shaders(self):
        return self._shaders

    def clear_shaders(self):
        self._shaders = []