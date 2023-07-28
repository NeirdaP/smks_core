from smks_core.logging import LOGGER, SPACE


class SupaException(Exception):
    pass


class ParallelError(SupaException):
    pass


#  __   ___       ___  __  ___    __
# /__` |__  |    |__  /  `  |  | /  \ |\ |
# .__/ |___ |___ |___ \__,  |  | \__/ | \|
class SelectionError(SupaException):
    pass


#  __             __   ___  __
# /__` |__|  /\  |__) |__  /__`
# .__/ |  | /~~\ |    |___ .__/
class NoShapeError(SupaException):
    pass


class TooManyShapesError(SupaException):
    def __init__(self, message, shapes):
        super(TooManyShapesError, self).__init__(message)
        self.shapes = shapes


class NoComponentsShapeError(SupaException):
    pass


#  __   ___  ___  __   __         ___  __   __
# |  \ |__  |__  /  \ |__)  |\/| |__  |__) /__`
# |__/ |___ |    \__/ |  \  |  | |___ |  \ .__/
class NoSkinClusterError(SupaException):
    pass


class InvalidBlendshapeNodeError(SupaException):
    pass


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
    pass


class MissingInfluencesError(SupaException):
    def __init__(self, missing_influences):
        LOGGER.error('missing_influences:')
        for influence in missing_influences:
            LOGGER.error(f'{SPACE}- {influence}')

        super(MissingInfluencesError, self).__init__(
            f'{len(missing_influences)} influences are missing. See script '
            f'editor for more details.')
        self.missing_influences = missing_influences


class AttributeNameError(SupaException):
    pass
