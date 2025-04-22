

class _SkinExportModel:
    def __init__(self):
        self._incremental_export = True

    @property
    def incremental_export(self):
        return self._incremental_export
