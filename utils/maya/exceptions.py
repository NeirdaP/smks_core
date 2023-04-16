class SupaException(Exception):
    def __init__(self, message):
        super(SupaException, self).__init__(message)

#  __   ___       ___  __  ___    __
# /__` |__  |    |__  /  `  |  | /  \ |\ |
# .__/ |___ |___ |___ \__,  |  | \__/ | \|
class SelectionError(SupaException):
    def __init__(self, message):
        super(SelectionError, self).__init__(message)


#  __             __   ___  __
# /__` |__|  /\  |__) |__  /__`
# .__/ |  | /~~\ |    |___ .__/
class NoShapeError(SupaException):
    def __init__(self, message):
        super(NoShapeError, self).__init__(message)


class TooManyShapesError(SupaException):
    def __init__(self, message, shapes):
        super(TooManyShapesError, self).__init__(message)
        self.shapes = shapes


class NoComponentsShapeError(SupaException):
    def __init__(self, message):
        super(NoComponentsShapeError, self).__init__(message)


#  __   ___  ___  __   __         ___  __   __
# |  \ |__  |__  /  \ |__)  |\/| |__  |__) /__`
# |__/ |___ |    \__/ |  \  |  | |___ |  \ .__/
class NoSkinClusterError(SupaException):
    def __init__(self, message):
        super(NoSkinClusterError, self).__init__(message)


class InvalidBlendshapeNodeError(SupaException):
    def __init__(self, message):
        super(InvalidBlendshapeNodeError, self).__init__(message)


#  __             __          __
# /__` |__|  /\  |  \ | |\ | / _`
# .__/ |  | /~~\ |__/ | | \| \__>
class ReferencedShadingError(SupaException):
    def __init__(self, message, reference, shape, shader):
        super(ReferencedShadingError, self).__init__(message)

        self.reference = reference
        self.shape = shape
        self.shader = shader


class MissingInfluenceError(SupaException):
    def __init__(self, message):
        super(MissingInfluenceError, self).__init__(message)


class AttributeNameError(SupaException):
    def __init__(self, message):
        super(AttributeNameError, self).__init__(message)
