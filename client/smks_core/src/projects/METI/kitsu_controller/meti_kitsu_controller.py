from typing import Any

from smks_core.pipe.kitsu.config import KitsuKey
from smks_core.pipe.kitsu.controller import KitsuController
from smks_core.pipe.kitsu.tools import (get_assets_from_shot,
                                        get_shots_from_episode,
                                        get_episode_name, authenticate_local)
from smks_core.src.projects.JOBS.kitsu_controller.config import (Priority,
                                                                 Tags)
from smks_core.src.projects.METI.kitsu_controller.config import (
    PROJECT_NAME, MetiDataKey)


class MetiKitsuController(KitsuController):
    """
    JOBS project KitsuController subclass.
    Defines JOBS specific ways to get characters, based on the
    valid_priorities property

    Properties:
        - character_priorities: tuple of valid priorities to identify
        characters
        from.
         - characters: list of asset names

    """
    @staticmethod
    def _is_valid_sub_data(asset, key, valid_values):
        return asset[KitsuKey.DATA].get(key) in valid_values

    @staticmethod
    def get_episode_order(episode):
        """
        Get JOBS specific episode order stored in data['order'] value.
        Args:
            episode:

        Returns:
        """
        data = episode[KitsuKey.DATA]
        order = data.get(MetiDataKey.ORDER)
        return order


    @classmethod
    def _filter_assets_by_sub_data(
            cls, assets, key: MetiDataKey, valid_values: list) -> list:
        """
        Get a list of asset names that have a corresponding sub_data value.
        Especially usefully to identify characters that have a
        specific priority sub data.
        Args:
            key:
            valid_values:

        Returns:
            List of filtered asset names
        """
        return [asset[KitsuKey.NAME] for asset in assets if
                cls._is_valid_sub_data(asset, key, valid_values)]

    @staticmethod
    def authenticate():
        """
        Perform authentication on kitsu host
        """
        authenticate_local()

    def __init__(self):
        super().__init__(project_name=PROJECT_NAME)

    @property
    def episode_names_by_order(self):
        # Extract items and sort them by the 'order' value
        episodes_order = []
        for episode in self.episodes:
            order = self.get_episode_order(episode)
            name = get_episode_name(episode)
            if order:
                episodes_order.append((name, int(order)))
        sorted_episodes = sorted(episodes_order, key=lambda x: x[1])
        return [item[0] for item in sorted_episodes]

    @property
    def character_tags(self) -> list:
        return [tag.value for tag in Tags]

    @property
    def kid_tags(self) -> list:
        return [tag.value for tag in (Tags.GIRL, Tags.BOY)]

    @property
    def adult_tags(self) -> list:
        return [tag.value for tag in (Tags.WOMAN, Tags.MAN)]

    @property
    def adult_priorities(self) -> list:
        return [Priority.METIER.value, Priority.SECONDARY.value]

    @property
    def characters(self) -> list:
        """
        On Jobs project, characters can be identified by referring to heir
        priorities that can either be:
         - Tags.WOMAN
         - Tags.MAN
         - Tags.GIRL
         - Tags.BOY
        Returns: list of asset names
        """
        return self._filter_assets_by_sub_data(self.assets,
                                               MetiDataKey.TAGS,
                                               self.character_tags)

    @property
    def kids(self) -> list:
        return self._filter_assets_by_sub_data(self.assets, MetiDataKey.TAGS,
                                               self.kid_tags)

    @property
    def adults(self) -> list:
        return self._filter_assets_by_sub_data(self.assets, MetiDataKey.TAGS,
                                               self.adult_tags)

    def get_shots_from_episode(self, episode):
        shots = get_shots_from_episode(episode)
        return shots

    def get_characters_from_episode(self, episode):
        characters = set()
        for shot in self.get_shots_from_episode(episode):
            assets = get_assets_from_shot(shot)
            characters.update(self._filter_assets_by_sub_data(
                    assets, MetiDataKey.TAGS, self.character_tags))
        return characters

    def get_asset_sub_data(self, asset_name: str, sub_data: MetiDataKey) -> Any:
        """
        Args:
            asset_name: kitsu asset_name
            sub_data: sub data key

        Returns:
            kitsu value stored in the sub_data key, from the dict returned
            by an asset 'data' key
        """
        asset = self.get_asset(asset_name)
        return asset[KitsuKey.DATA].get(sub_data)

    def get_asset_priority(self, asset_name) -> str:
        """
        Args:
            asset_name: kitsu asset name

        Returns:
            priority string value.
        """
        return self.get_asset_sub_data(asset_name, MetiDataKey.PRIORITY)

    def get_asset_tags(self, asset_name) -> str:
        """

        Args:
            asset_name: kitsu asset name

        Returns:

        """
        return self.get_asset_sub_data(asset_name, MetiDataKey.TAGS)

    def is_adult(self, asset_name: str) -> bool:
        """
        Args:
            asset_name: kitsu asset name

        Returns:
            True if corresponding kitsu asset, is an adult.
        """
        return asset_name in self.adults

    def is_kid(self, asset_name: str) -> bool:
        """
        Args:
            asset_name: kitsu asset name

        Returns:
            True if corresponding kitsu asset, is an adult.
        """
        return asset_name in self.kids

    def is_woman(self, asset_name):
        tags = self.get_asset_tags(asset_name)
        if tags is None:
            return False
        return 'Femme' in tags

    def has_eyelashes(self, asset_name):
        return self.is_woman(asset_name)
    