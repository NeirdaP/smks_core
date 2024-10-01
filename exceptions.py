from smks_core.python.lists import print_list


class SupaException(Exception): pass


class FileTypeError(SupaException):
    def __init__(self, message):
        super(FileTypeError, self).__init__(message)


class ListSizeError(SupaException):
    def __init__(self, message):
        super(ListSizeError, self).__init__(message)


# |\/|  /\  \ /  /\
# |  | /~~\  |  /~~\
class MayaVersionError(SupaException): pass


class AttributeNameError(SupaException): pass


class MissingResetAttributeError(SupaException): pass


class TransformError(SupaException): pass


class InputError(SupaException): pass


class HistoryError(SupaException): pass


class HierarchyError(SupaException): pass


class MatrixSpaceError(SupaException): pass


class SnapTargetError(SupaException):
    def __init__(self, snap_targets):
        message = 'Some snap targets are missing:\n'
        for item, snap_target in snap_targets:
            message += f'{item} -> {snap_target}\n'
        super().__init__(message)


#  __   ___       ___  __  ___    __
# /__` |__  |    |__  /  `  |  | /  \ |\ |
# .__/ |___ |___ |___ \__,  |  | \__/ | \|
class SelectionError(SupaException): pass


class NoSelectedDeformableError(SupaException): pass

#  __             __   ___  __
# /__` |__|  /\  |__) |__  /__`
# .__/ |  | /~~\ |    |___ .__/
class NoShapeError(SupaException): pass


class NoIntermediateShapeError(SupaException): pass


class TooManyShapesError(SupaException):
    def __init__(self, message, shapes):
        super().__init__(message)
        self.shapes = shapes


class NoComponentsShapeError(SupaException): pass


class TooManyDeformablesError(SupaException): pass


class NormalError(SupaException): pass


class ParallelError(SupaException): pass


#  __   ___  ___  __   __         ___  __   __
# |  \ |__  |__  /  \ |__)  |\/| |__  |__) /__`
# |__/ |___ |    \__/ |  \  |  | |___ |  \ .__/
class NoSkinClusterError(SupaException): pass


class NoSkinWeightsData(SupaException): pass


class MultipleSkinClustersError(SupaException):
    def __init__(self, item, skin_clusters):
        print_list(skin_clusters, f'{item} skinCluster')
        super().__init__(f'Expected only one single skinCluster deforming '
                         f'{item}, got {len(skin_clusters)} skinCluster '
                         f'nodes. See script editor for more details.')
        self.item = item
        self.skin_clusters = skin_clusters


class MissingInfluencesError(SupaException):
    def __init__(self, missing_influences):
        print('missing_influences:')
        for influence in missing_influences:
            print(f'    - {influence}')
        super().__init__(
            f'{len(missing_influences)} influences are missing. See script '
            f'editor for more details.')
        self.missing_influences = missing_influences


class InvalidBlendshapeNodeError(SupaException): pass


#  __             __          __
# /__` |__|  /\  |  \ | |\ | / _`
# .__/ |  | /~~\ |__/ | | \| \__>
class ReferencedShadingError(SupaException):
    def __init__(self, message, reference, shape, shader):
        super().__init__(message)
        self.reference = reference
        self.shape = shape
        self.shader = shader


#  __        __   __             __   __             ___
# / _` |    /  \ |__)  /\  |    /__` /  `  /\  |    |__
# \__> |___ \__/ |__) /~~\ |___ .__/ \__, /~~\ |___ |___
class GlobalScaleError(SupaException): pass


class KinematicsSettingsError(SupaException): pass


class WrongAssetStructureFormatError(SupaException): pass


class RigModeError(SupaException): pass


class DirectoryPathError(SupaException): pass


class NoAllSkinSetMembersError(SupaException): pass


class NoInMeshConnectionError(SupaException): pass


class TooManyInMeshConnectionsError(SupaException): pass

class DeprecatedDeformerDataError(SupaException): pass
