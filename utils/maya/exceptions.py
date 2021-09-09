
class InvalidBlendshapeNodeError(Exception):
    def __init__(self, message):
        super(InvalidBlendshapeNodeError, self).__init__(message)


class NoShapeError(Exception):
    def __init__(self, message):
        super(NoShapeError, self).__init__(message)


class ReferencedShadingError(Exception):
    def __init__(self, message, reference, shape, shader):
        super(ReferencedShadingError, self).__init__(message)

        self.reference = reference
        self.shape = shape
        self.shader = shader


class NoSkinClusterError(Exception):
    def __init__(self, message):
        super(NoSkinClusterError, self).__init__(message)
