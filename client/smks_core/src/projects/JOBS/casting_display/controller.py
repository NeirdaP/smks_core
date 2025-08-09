import pymel.core as pm

from smks_core.src.projects.JOBS.kitsu_controller.jobs_kitsu_controller import JobsKitsuController
from smks_core.src.projects.JOBS.casting_display.config import (
    RIG_COMPOUND_GRP_NAME)
from smks_core.src.qt.decorators import show_error_dialog
from smks_core.src.qt.blocks.message_widget import MessageWidget


class CastingDisplay(object):
    """
    Controller that interacts with the CastingDisplayDialog view and allows
    user to select and display a specific set of groups based on a Kitsu
    Asset Casting dict.
    """
    def __init__(self, view=None, asset_name=None):
        super().__init__()
        self._view = view
        self.kitsu_controller = JobsKitsuController()
        self._episode = None

        if isinstance(asset_name, bool):
            self.set_all_compounds(asset_name)
        elif asset_name:
            self.display_asset_compounds(asset_name)
        self.message_widget = None

    @property
    def view(self):
        return self._view

    @property
    def characters(self):
        return self.kitsu_controller.characters

    @property
    def episodes(self):
        return self.kitsu_controller.episodes

    @property
    def episode(self):
        return self.kitsu_controller.get_episode(self._episode)

    @property
    def episode_names(self):
        episode_names_list = self.kitsu_controller.episode_names_by_order
        episode_names_list.insert(0, 'None')
        return episode_names_list

    @property
    def rig_compound_grp(self):
        rig_compound_groups = pm.ls(RIG_COMPOUND_GRP_NAME)
        amount = len(rig_compound_groups)
        if amount != 1:
            single = 'single ' if amount > 1 else ''
            raise NameError(f'Expected a {single}\'{RIG_COMPOUND_GRP_NAME}\', '
                            f'got: {amount}')
        return pm.PyNode(RIG_COMPOUND_GRP_NAME)

    @property
    def compound_grps(self):
        return self.rig_compound_grp.listRelatives(c=True, type='transform')

    @property
    def episode_characters(self):
        if self.episode is None:
            return []
        return self.kitsu_controller.get_characters_from_episode(self.episode)

    def set_all_compounds(self, state):
        for compound_grp in self.compound_grps:
            compound_grp.v.set(state)
        if state:
            self.display_message('all assets')
        else:
            self.display_message('no asset')

    def set_episode(self, episode_name):
        self._episode = episode_name

    def display_message(self, message):
        self.message_widget = MessageWidget(f'Now displaying {message}')
        self.message_widget.show()
        self.message_widget.center_message()

    @show_error_dialog
    def display_asset_compounds(self, asset_name: str) -> None:
        casting = self.kitsu_controller.get_asset_casting(asset_name)
        for compound_grp in self.compound_grps:
            compound_grp.v.set(compound_grp in casting)
        self.display_message(asset_name)

    def run(self):
        self.view.set_controller(self)
        self.view.show()
