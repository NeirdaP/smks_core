from pathlib import Path

from maya import cmds

from smks_core.src.exceptions import (NoAllSkinSetMembersError,
                                      UserCancelledError)
from smks_core.src.maya.decorators import undoable
from smks_core.src.maya.nodes.xforms.change_shape import set_items_shape_data
from smks_core.src.maya.ui.panels import close_node_editor_windows
from smks_core.src.pymonk.controllers.view_controllers._base_view_controller\
    import _PymonkBaseViewController
from smks_core.src.pymonk.core.assets.asset import Asset
from smks_core.src.pymonk.core.exceptions.builders import ExistingRigError
from smks_core.src.pymonk.core.exceptions.limbs.anims import NoAnimsError
from smks_core.src.pymonk.core.maya.limb_part_tools.anims.anim_shape_data\
    import get_anims_shape_data
from smks_core.src.pymonk.core.maya.limb_part_tools.anims.get import (
    get_selected_anim_controllers, get_anim_recursive)
from smks_core.src.python.dicts import print_dict
from smks_core.src.python.json_tools import (get_ordered_dict_from_file,
                                             write_json_file)
from smks_core.src.python.time import measure_elapsed_time
from smks_core.src.qt.decorators import show_error_dialog
from smks_core.src.qt.dialogs.confirm_dialog import RoundedConfirmDialog
from smks_core.src.qt.utils import get_user_confirm
from smks_core.src.pymonk.controllers._decorators import log_time_and_status
from supa.lib.py_tools.projects.config import get_asset_patch_function


class _PymonkViewRigController(_PymonkBaseViewController):
    """
    Concern: Provide a view related api to handle rig building, based on the
    model's data, while updating the progress dialog and printing reports
    """
    # region Private Properties
    @property
    def anim_shape_data_directory(self) -> Path:
        return self._model.pipe.anim_shape_data_directory

    @property
    def selected_anims(self):
        return get_selected_anim_controllers()
    # endregion

    # region Public Methods
    def set_animation_mode(self, asset: Asset):
        """
        Set asset's animation mode and display a message in Maya UI.
        """
        asset.set_animation_mode()
        self._maya_view.message('Animation mode')
        # self.maya_controller.set_maya_to_animation_mode()

    @measure_elapsed_time
    @log_time_and_status
    def backup_skin_weights(self):
        """
        Save skin weights from every geometry that is a member of the
        all_skin_set.
        """
        amount = len(self._skinning.all_skin_set_members)
        self._view.progress_dialog.start(self._skinning, amount)
        self._logger.debug(f'all_skin_set has: {amount} member geometries.')
        try:
            self._skinning.export_all_skin_set_members_skin_weights()
            self._logger.info('Successfully exported skin weights.')
        except NoAllSkinSetMembersError as e:
            self._logger.warning(str(e))

    @log_time_and_status
    def build_asset_rig(self, asset: Asset):
        """
        - Build the rig controllers for every limb of the asset
        - constrain the msh_grp to the fly anim controller (optional).
        (you need to create an asset and build its guides first).
        Args:
            asset: Pymonk MayaAsset instance.
        """
        # particle = 're -' if rebuild else ''
        close_node_editor_windows()
        # LOGGER.flush_log_file()

        self._view.progress_dialog.start(asset, asset.size)

        asset.build_all_rig(actorize_msh_grp=self._model.constrain_msh_grp)

        if self._model.auto_skin:
            self._restore_skin_weights()

        project_name = self._model.pipe.project_name
        self._run_asset_patch(project_name, asset)

        self._run_quality_checks(asset)

        self.set_animation_mode(asset)

    @measure_elapsed_time
    @undoable
    def build_or_rebuild_asset_rig(self, asset):
        """
        Create or rebuild asset rig for every limb of the asset.
        """
        try:
            self.build_asset_rig(asset=asset)
        except ExistingRigError as e:
            if get_user_confirm(f'{e}\nWould you like to rebuild them?'):
                self._delete_asset_rig(asset)
                self.build_asset_rig(asset)
            else:
                self._report.print_final_report()
                raise e

    @show_error_dialog
    @log_time_and_status
    def delete_asset_rig(self, asset):
        """
        Delete the rig for every limb of the asset
        """
        dialog = RoundedConfirmDialog('You are about to delete all animation '
                               'controllers and rigging systems. Limbs and '
                               'guides will remain, allowing you to rebuild '
                               'the rig if necessary.\n'
                               'Do you want to continue?')
        if dialog.exec_():
            self._view.show_progress_dialog()

            if self._skinning.all_skin_set_members:
                try:
                    # if self._model.auto_backup:  # disabled: better to ask user
                    backup_skin_weights = get_user_confirm(
                            f'Would you like to export skin weights?')
                    if backup_skin_weights:
                        self.backup_skin_weights()
                except UserCancelledError as e:
                    self.logger.info(str(e))

            self._delete_asset_rig(asset)

    @show_error_dialog
    @log_time_and_status
    def export_anims_shape(self, asset):
        """
        Export anim controllers shapes
        """
        self._progress_dialog.start(asset, asset.size)
        try:
            # TODO - FIX
            shape_data = get_anims_shape_data(asset.root, recursive=True)
            file_path = self.get_shape_data_export_file_path(
                    data_directory=self.anim_shape_data_directory,
                    auto=self._model.auto_backup)
            if write_json_file(shape_data, file_path):
                self._logger.info(f'Anim shapes exported at: {file_path}')
        except Exception as e:
            self._logger.warning(str(e))

    @undoable
    @show_error_dialog
    @log_time_and_status
    def import_anims_shape(self, asset: Asset):
        """
        - Import anim controllers shape data from a json file
        - modify the matching asset animation controllers' shapes.
        Note: if any anim controllers is selected, only selected anims may be
        modified.
        """
        user_file_path = self.get_existing_file_path_from_user(
                self.anim_shape_data_directory)

        shape_data = get_ordered_dict_from_file(user_file_path)
        try:
            anims = self._get_filtered_anims(asset)
            set_items_shape_data(anims, shape_data)

        except NoAnimsError as e:
            raise NoAnimsError(f'{str(e)}.\nPlease build asset rig before '
                               f'importing anims shape data.')
        self._maya_view.message('Guides joints shapes have been successfully '
                                'updated.')
    # endregion

    # region Private Methods
    def _get_filtered_anims(self, asset):
        asset_anims = get_anim_recursive(asset.root)
        selected_anims = self.selected_anims
        if not selected_anims:
            return asset_anims
        return [_ for _ in asset_anims if _ in selected_anims]

    def _restore_skin_weights(self):
        """
        If a non-empty all_skin_set has geometry members, tries to import
        saves skin weights on them.
        """
        all_skin_set_members = self._skinning.all_skin_set_members
        if not all_skin_set_members:
            return

        amount = len(all_skin_set_members)
        self._view.progress_dialog.start(self._skinning, amount)
        self._logger.info(f'Restoring skin weights on {amount} geometries.')
        try:
            self._skinning.import_skin_weight_on_items(all_skin_set_members)
        except Exception as e:
            self._logger.warning(str(e))
        finally:
            self._logger.info('Successfully restored skin weights.')

    @log_time_and_status
    def _run_asset_patch(self, project_name: str, asset: Asset) -> bool:
        """
        Args:
            project_name: project name str.
            asset: MayaAsset instance.

        Returns:
            True if a patch has been run, False otherwise.
        """
        self._view.progress_dialog.start(asset, 1)

        patch = get_asset_patch_function(project_name, asset.name)
        if patch:
            self._logger.info(f'Running asset patch function: {patch}')
            patch()
            self._view.progress_dialog.increment_progress()
            self._logger.info(f'Asset Patch has been successfully ran on '
                              f'asset: {asset.name}.')
            return True
        else:
            self._logger.info(f'No Patch could be found from project_name: '
                             f'{project_name}, asset: {asset.name}.')
            return False

    def _check_rotate_orders(self):
        valid_ro_dict = {
            'position_anim': 'xzy',
            'traj_anim': 'xzy',
            'fly_anim': 'xzy',
            'cog_1_anim': 'xzy',
            'spine_1_anim': 'xzy',
            'spine_2_anim': 'xzy',
            'spine_3_anim': 'xzy',
            'chest_anim': 'xzy',
            'neck_anim': 'xzy',
            'neck_1_anim': 'xzy',
            'neck_2_anim': 'xzy',
            'head_1_anim': 'xzy',

            'l_indexfinger_1_anim': 'xzy',
            'l_indexfinger_2_anim': 'xzy',
            'l_indexfinger_3_anim': 'xzy',
            'r_indexfinger_1_anim': 'xzy',
            'r_indexfinger_2_anim': 'xzy',
            'r_indexfinger_3_anim': 'xzy',

            'l_thumbfinger_1_anim': 'xzy',
            'l_thumbfinger_2_anim': 'xzy',
            'l_thumbfinger_3_anim': 'xzy',
            'r_thumbfinger_1_anim': 'xzy',
            'r_thumbfinger_2_anim': 'xzy',
            'r_thumbfinger_3_anim': 'xzy',

            'l_arm_1_anim': 'yxz',
            'l_arm_2_anim': 'yxz',
            'r_arm_1_anim': 'yxz',
            'r_arm_2_anim': 'yxz',
            'l_leg_1_anim': 'yxz',
            'r_leg_1_anim': 'yxz',
            'l_leg_2_anim': 'yxz',
            'r_leg_2_anim': 'yxz',

            'l_hand_1_anim': 'zxy',
            'r_hand_1_anim': 'zxy',
            'l_hand_ik_anim': 'zxy',
            'r_hand_ik_anim': 'zxy',
        }
        ro_dict = {}
        for anim in cmds.ls('*_anim'):
            rotate_order = cmds.getAttr(f'{anim}.ro', asString=True)
            if rotate_order not in ro_dict:
                ro_dict[rotate_order] = []
            ro_dict[rotate_order].append(anim)

            valid_rotate_order = valid_ro_dict.get(anim)
            if valid_rotate_order and rotate_order != valid_rotate_order:
                self.logger.error(f'expected {valid_rotate_order} on {anim}, '
                                  f'got: {rotate_order}.')
        print_dict(ro_dict, 'ro_dict')
        # print_dict_unfold(ro_dict)  # too verbose

    @log_time_and_status
    def _run_quality_checks(self, asset: Asset):
        self._view.progress_dialog.start(asset, 1)
        self._check_rotate_orders()


    @measure_elapsed_time
    def _delete_asset_rig(self, asset: Asset):
        """
        Delete the rig for every limb of the asset
        """
        self._view.progress_dialog.start(asset, asset.size)
        self._logger.info('Deleting asset rig')
        asset.delete_all_rig()
        self._logger.info('Asset Rig has been successfully deleted.')
    # endregion
