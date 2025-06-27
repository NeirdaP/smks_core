from abc import ABC

from smks_core.src.logging.singletons import LOGGER
from smks_core.pipe.kitsu.config import KitsuKey
from smks_core.pipe.kitsu.exceptions import NoProjectError, ProjectNameError
from smks_core.pipe.kitsu.tools import (get_kitsu_asset, authenticate,
                                        get_asset_id, get_kitsu_project,
                                        get_all_projects, get_asset_casting,
                                        get_all_assets, clear_cache,
                                        get_all_episodes,
                                        get_shots_from_episode)


class KitsuController(ABC):
    """
    Generic KitsuController to get asset data from Kitsu
    """
    def __init__(self, project_name: str=None):
        super().__init__()
        self.authenticate()
        clear_cache()
        self._project_name = None

        if project_name:
            self.project_name = project_name
        else:
            self.project_name = self.get_project_name_from_user()

    @staticmethod
    def authenticate():
        """
        Perform authentication on kitsu host
        """
        authenticate()

    @property
    def projects(self):
        return get_all_projects()

    @property
    def project_names(self):
        return [_.get(KitsuKey.NAME) for _ in self.projects]

    @property
    def project_name(self):
        if not self._project_name:
            raise NoProjectError(f'Expected project name, got: '
                                 f'{self.project_name}')

        return self._project_name

    @project_name.setter
    def project_name(self, project_name):
        if not project_name in self.project_names:
            raise ProjectNameError('project_name is not in the projects list.')
        self._project_name = project_name
        LOGGER.info(f'Kitsu project is now set to: {self.project_name}')

    @property
    def project(self):
        return get_kitsu_project(self.project_name)


    @property
    def episodes(self):
        return get_all_episodes(self.project)

    @property
    def episode_names(self):
        return [episode[KitsuKey.NAME] for episode in self.episodes]

    @property
    def assets(self):
        return get_all_assets(self.project)

    @property
    def characters(self):
        raise NotImplementedError('Please define how characters could be '
                                  'identified from other assets.')

    @staticmethod
    def get_shots_from_episode(episode):
        return get_shots_from_episode(episode)

    def get_asset_id(self, asset_name):
        return get_asset_id(self.project_name, asset_name)

    def get_asset(self, asset_name: str) -> dict:
        return get_kitsu_asset(self.project_name, asset_name)

    def get_episode(self, episode_name: str) -> dict:
        for episode in self.episodes:
            if episode[KitsuKey.NAME] == episode_name:
                return episode

    def get_asset_casting(self, asset_name: str) -> list:
        casting = get_asset_casting(self.project_name, asset_name)
        return casting

    def get_project_name_from_user(self):
        raise NotImplementedError('Please overwrite this method and '
                                  'implement a project name selector '
                                  'interface.')
