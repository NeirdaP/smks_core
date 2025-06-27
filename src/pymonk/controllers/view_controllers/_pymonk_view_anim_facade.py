from smks_core.src.logging.singletons import LOGGER
from smks_core.src.maya.animation.pymel import reset_items_attrs
from smks_core.src.maya.decorators import undoable
from smks_core.src.maya.pymel_scene import select_items
from smks_core.src.pymonk.core.assets.utils import select_all_asset_controllers
from smks_core.src.pymonk.core.maya.limb_part_tools.anims.display import (
    set_level_of_detail_recursively)
from smks_core.src.python.time import measure_elapsed_time


class _PymonkViewAnimFacade:

    @property
    def selected_asset(self):
        """TODO - Fix"""
        raise NotImplementedError('Please implement or move elsewhere')
        return self._bla.selected_asset

    @undoable
    @measure_elapsed_time
    def flip_selected(self):
        """
        Flip selected controllers
        """

        asset = self.selected_asset
        assert asset, f'Expected an asset, got: {asset}'

        selected_anims = self.selected_fk_anims
        assert selected_anims, f'Expected selected_anims, got: {selected_anims}'

        amount = len(selected_anims)
        # self.job.start_progress(asset, amount,
        #                         status=f'Getting mirror table from '
        #                                            f'{amount} selected '
        #                                            f'controllers')
        LOGGER.info(f'Querying mirror table from side: {self.from_side}...')
        mirror_table = asset.get_mirror_table(selected_anims,
                                              from_side=self.mirror_from_side)
        # self.job.end_progress(f'mirror_table has been '
        #                                   f'successfully queried.')

        # ---------------------------------------------------
        filtered_amount = len(mirror_table)
        # self.job.start_progress(asset, filtered_amount,
        #                         status=f'Mirroring '
        #                                            f'{filtered_amount} '
        #                                            f'filtered controllers')
        mirrored = asset.flip_anims_from_table(mirror_table)
        # self.job.end_progress(f'{mirrored}/{amount} controllers '
        #                                   f'have been successfully mirrored.')

        # self.message(f'Mirrored {all_asset_controllers} controllers.')

    @undoable
    @measure_elapsed_time
    def mirror_selected(self):
        """
        Mirror selected controllers
        """

        asset = self.selected_asset
        assert asset, f'Expected an asset, got: {asset}'

        selected_anims = self.selected_fk_anims
        assert selected_anims, f'Expected selected_anims, got: {selected_anims}'

        amount = len(selected_anims)
        # self.job.start_progress(asset, amount,
        #                         status=f'Getting mirror table from '
        #                                            f'{amount} selected '
        #                                            f'controllers')
        LOGGER.info(f'Querying mirror table from side: {self.from_side}...')
        mirror_table = asset.get_mirror_table(selected_anims,
                                              from_side=self.from_side)
        # self.job.end_progress(f'mirror_table has been '
        #                                   f'successfully queried.')

        # ---------------------------------------------------
        filtered_amount = len(mirror_table)
        # self.job.start_progress(asset, filtered_amount,
        #                         status=f'Mirroring '
        #                                            f'{filtered_amount} '
        #                                            f'filtered controllers')
        mirrored = asset.animation.mirror_anims_from_table(mirror_table)
        # self.job.end_progress(f'{mirrored}/{amount} controllers '
        #                                   f'have been successfully mirrored.')

        # self.message(f'Mirrored {all_asset_controllers} controllers.')

    def select_all(self):
        """
        Select all asset's controllers
        """
        select_all_asset_controllers(self.selected_asset)

    def select_additional_anims(self):
        """
        Select additional animation controllers (anims) that are not part of
        the asset.
        """
        assets = self.assets
        assert assets, f'Expected an assets, got: {assets}'
        all_anims = set(self.maya_controller.anim_controllers)
        asset_anims = set()
        for asset in assets:
            asset_anims = asset_anims.union(set(asset.recursive_child_anims))
        additional_anims = list(all_anims - asset_anims)
        self.message(f'Found {len(additional_anims)} that are not connected '
                     f'to assets: {[asset.name for asset in assets]}.')
        select_items(additional_anims)

    def reset_selected(self):
        """
        Reset selected controllers
        """
        asset = self.selected_asset
        assert asset, f'Expected an asset, got: {asset}'

        selected_anims = self.selected_fk_anims
        assert selected_anims, f'Expected selected_anims, got: {selected_anims}'

        amount = len(selected_anims)

        # self.job.start_progress(asset, amount,
        #                         status=f'Resetting {amount} '
        #                                            f'selected controllers')
        # self.maya_controller.reset_anim_controllers(selected_anims)
        reset_items_attrs(selected_anims)
        # self.job.end_progress(f'{amount} controllers have been '
        #                                   f'successfully reset.')

        self.message(f'Reset {amount} controllers.')

    def reset_all(self):
        """
        Reset all asset's controllers
        """
        self._reset_all(self.selected_asset)


    def set_level_of_detail(self, level):
        """
        Set the level of detail for the nodes in the current models.

        Args:
            level: The level of detail.

        Returns:
            None.
        """
        set_level_of_detail_recursively(self.selected_asset.root, level)
