from typing import List, Tuple, Callable


class ContextMenuController:
    """
    Concern: gather methods to generate context menus
    """
    def get_asset_animate_action_settings(self) -> tuple:
        return ((self.select_all, 'select'),
                (self.reset_all, 'reset'))

    def get_asset_edit_action_settings(self) -> List[Tuple[Callable, str]]:
        raise DeprecationWarning('Please stop using')
        return [(self.rename_asset, 'set_value'),
                (self.select_and_apply_preset, 'preset'),
                (self._mirror_asset_limbs, 'mirror_asset_limbs'),
                (self.delete_asset_limbs, 'delete'),
                ('Guides', 'asset_guides'),
                (self.build_or_rebuild_asset_guides, 'asset_guides'),
                (self.mirror_asset_guides, 'mirror_asset_guides'),
                (self.mirror_asset_guides_with_custom_shapes,
                 'mirror_asset_guides_with_custom_shapes'),
                (self.delete_asset_guides, 'delete'),
                ('Mod', 'eye'),
                (self.build_or_rebuild_asset_mod, 'eye'),
                (self.delete_asset_mod, 'delete'),
                ('Rig', 'rig'),
                (self._build_or_rebuild_asset_rig, 'rig'),
                (self._delete_asset_rig, 'delete'),
                ]

    def get_limb_edit_action_settings(self):
        """
        DEPRECATED
        Subclassed get_limb_edit_action_settings method with hovered (from
        graph) methods.
        Returns:
             tuple (callback, icon_name).

        """
        return [(self.add_child_limb_on_hovered, 'add'),
                (self.parent_selected_limbs, 'parent'),
                (self.set_follower_limbs, 'follower'),
                (self.add_limb_geometries_on_hovered, 'geometries'),
                (self.remove_limb_geometries_from_hovered, 'geometries'),
                # (self.controller.mirror_limb, 'mirror_limb'),
                (self.delete_hovered_limbs, 'delete'),
                ('Guides', 'asset_guides'),
                (self.create_or_rebuild_guides_on_hovered, 'add'),
                (self.mirror_limb_guides, 'mirror_limb_guides'), (
                self.mirror_limb_guides_with_custom_shapes,
                'mirror_limb_guides_with_custom_shapes'),
                (self.delete_target_limbs_guides, 'delete'), ('Mod', 'eye'),
                (self.create_limb_mod, 'eye'), ('Rig', 'rig'),
                (self.build_limb_rig, 'add'),
                (self.connect_selected_anims_as_fk, 'fk'),
                (self.connect_selected_anims_as_ik, 'ik'),
                (self.connect_selected_anims_as_leader, 'leader'),
                (self.connect_selected_anims_as_follower, 'follower'),
                (self.reset_connected_fk_anims, 'fk'),
                (self.reset_connected_ik_anims, 'fk'),
                (self.reset_connected_leader_anims, 'leader'),
                (self.reset_connected_follower_anims, 'follower'),
                (self.delete_hovered_limbs_rig, 'delete'), ]

    def get_limb_edit_action_settings(self) -> List[Tuple[Callable, str]]:
        raise DeprecationWarning('Please stop using')
        return [(self.add_child_limb_on_selected, 'add'),
                (self._parent_selected_limbs, 'parent'),
                (self.set_follower_limbs, 'follower'),
                (self.add_limb_geometries_on_selected, 'geometries'), (
                self.remove_limb_geometries_from_selected,
                'geometries'),
                # (self.controller.mirror_limb, 'mirror_limb'),
                (self.delete_selected_limbs, 'delete'),
                ('Guides', 'asset_guides'),
                (self.create_or_rebuild_guides_on_selected, 'add'),
                (self.mirror_limb_guides, 'mirror_limb_guides'), (
                self.mirror_limb_guides_with_custom_shapes,
                'mirror_limb_guides_with_custom_shapes'),
                (self.delete_target_limbs_guides, 'delete'),
                ('Mod', 'eye'), (self.create_limb_mod, 'eye'),
                ('Rig', 'rig'), (self.build_limb_rig, 'add'),
                (self.connect_selected_anims_as_fk, 'fk'),
                (self.connect_selected_anims_as_ik, 'ik'),
                (self.connect_selected_anims_as_leader, 'leader'),
                (self.connect_selected_anims_as_follower, 'follower'),
                (self.reset_connected_fk_anims, 'fk'),
                (self.reset_connected_ik_anims, 'fk'),
                (self.reset_connected_leader_anims, 'leader'),
                (self.reset_connected_follower_anims, 'follower'),
                (self.delete_selected_limbs_rig, 'delete'),
                ]
