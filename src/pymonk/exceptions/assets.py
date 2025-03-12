from smks_core.src.pymonk.exceptions import PymonkException


class ExistingAssetStructureError(PymonkException): pass


class AssetNameError(PymonkException): pass


class NoBackgroundPathError(PymonkException): pass