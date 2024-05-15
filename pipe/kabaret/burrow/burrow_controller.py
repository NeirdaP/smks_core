from smks_core.pipe._abstract_pipe_controller import AbstractPipeController
from smks_core.pipe.kabaret.burrow.assets import get_asset_name

from smks_core.pipe.kabaret.burrow.projects import get_project_from_task
from smks_core.pipe.kabaret.burrow.tasks import (get_current_burrow_task,
                                                 get_asset_from_task)


class BurrowController(AbstractPipeController):
    """
    Generic controller with:
     - basic maya, selection functionalities (by object type, etc...)
     - naming convention selection
    """

    def __init__(self):
        super().__init__()
        self._current_task = get_current_burrow_task()
        self._project = get_project_from_task(self.current_task)
        self._asset = get_asset_from_task(self.current_task)

    @property
    def project(self):
        return self._project

    @property
    def asset(self):
        """
        Returns (Kabaret Asset): Kabaret asset from current task
        """
        return self._asset

    @property
    def asset_name(self):
        """
        Get asset name from current Maya Kabaret Scene
        """
        asset = self.asset
        return get_asset_name(asset) if asset else None
