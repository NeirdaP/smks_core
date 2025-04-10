from smks_core.src.pymonk.core.exceptions import PymonkException


class ExistingAssetStructureError(PymonkException): pass


class AssetNameError(PymonkException): pass


class NoBackgroundPathError(PymonkException): pass


class NoAssetError(PymonkException): pass
