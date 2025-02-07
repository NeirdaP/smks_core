from smks_core.pymonk.assets.maya.maya_asset import MayaAsset


class OutdatedMayaAsset(MayaAsset):
    def __init__(self, *args, **kwargs):
        self._exceptions = []
        try:
            super().__init__(*args, **kwargs)
        except Exception as e:
            self._exceptions.append(e)

    @property
    def exceptions(self):
        return self._exceptions
