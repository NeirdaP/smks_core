from typing import List

from pymel.core.nodetypes import Transform

from smks_core.src.logging import LOGGER, SPACE
from smks_core.src.maya.decorators import undoable

from smks_core.src.maya.nodes.create import update_with_nurbs
from smks_core.src.maya.nodes.deformers.tools import MirrorFfd
from smks_core.src.maya.rigging.create_placed_item import create_placed_items
from smks_core.src.maya.rigging.display import set_auto_color

from smks_core.src.maya.rigging.orient import reorient_items
from smks_core.src.maya.rigging.rig_ffd import rig_ffd
from smks_core.src.maya.rigging.rig_ik_chain import create_ik_chain_from_curve

from smks_core.src.maya.rigging.smart_create import smart_create_items, Mode
from smks_core.src.maya.rigging.update_item_shape import update_items_shape
from smks_core.src.maya.rigging.utils import rig_items, rig_curve

from supa.lib.py_tools.features.rigging_dialog.model.rigging_dialog_model\
    import RiggingDialogModel


class MayaBuildFacade:
    def __init__(self, model: RiggingDialogModel):
        self._model = model

    # region Properties
    @property
    def model(self):
        return self._model

    @property
    def transform_type(self):
        return self.model.transform_type

    @property
    def shape_type(self):
        return self.model.shape_type

    @property
    def shape_preset(self):
        return self.model.shape_preset

    @property
    def aim_axis(self):
        return self.model.aim_axis

    @property
    def replace_shape(self):
        return self.model.replace_shape

    @property
    def ui_naming_convention(self):
        return self.model.ui_naming_convention

    @property
    def scale_vec(self):
        return self.model.scale_vec

    @property
    def rig_mode(self):
        return self.model.rig_mode

    @property
    def auto_color(self):
        return self.model.auto_color

    @property
    def up_axis(self):
        return self.model.up_axis

    @property
    def auto_up_axis(self):
        return self.model.auto_up_axis

    @property
    def add_nulls(self):
        return self.model.add_nulls

    @property
    def scale(self):
        return self.model.scale

    @property
    def joints_amount(self):
        return self.model.joints_amount

    @property
    def up_object(self):
        return self.model.up_object

    @property
    def joints_radius(self):
        return self.model.joints_radius

    @property
    def right_to_left_axis(self):
        return self.model.right_to_left_axis

    @property
    def auto_skin(self):
        return self.model.auto_skin

    @property
    def auto_rig(self):
        return self.model.auto_rig

    @property
    def center_selection_seq(self):
        return self.model.center_selection_seq

    @property
    def ups_selection_seq(self):
        return self.model.ups_selection_seq

    @property
    def show_local_axes(self):
        return self.model.show_local_axes

    @property
    def auto_orient(self):
        return self.model.auto_orient

    @property
    def auto_parent(self):
        return self.model.auto_parent

    @property
    def mirror_plane(self):
        return self.model.mirror_plane
    # endregion

    # region Public Methods
    def create_items(self, mode, items, ref_transforms):
        """
        Triggers a smart items creation depending on selected parameters
        and current selection
        """
        smart_create_items(transform_type=self.transform_type,
                           shape_type=self.shape_type,
                           shape_preset=self.shape_preset,
                           shape_direction=self.aim_axis,
                           ref_transforms=ref_transforms,
                           selected_items=items,
                           mode=mode)

    def create_multiple_items(self,
                              mode: Mode,
                              selected_items: List,
                              ref_transforms: List):
        """
        Triggers a smart items creation depending on selected parameters
        and current selection
        """
        for item in selected_items:
            smart_create_items(transform_type=self.transform_type,
                               shape_type=self.shape_type,
                               shape_preset=self.shape_preset,
                               shape_direction=self.aim_axis,
                               ref_transforms=ref_transforms,
                               selected_items=[item], mode=mode)

    @undoable
    def update_shape_from_shape_preset(self, items):
        """Use selected shape preset to update selected transforms' shape."""
        return update_with_nurbs(items, replace=self.replace_shape,
                                 naming_convention=self.ui_naming_convention,
                                 scale=self.scale_vec,
                                 shape_direction=self.aim_axis,
                                 shape_preset=self.shape_preset)

    @undoable
    def update_shape_with_locator_shape(self, transforms):
        """
        TODO - Fix
        Returns:
        """
        raise NotImplementedError(
            'Please use a different function than deprecated '
            'smks_core.rigging.create.create_items()')
        # ref_shape_item = create.create_items(
        #     transform_type=DEFAULT_TRANSFORM_TYPE,
        #     shape_type='locator',
        #     shape_preset=None,
        #     shape_direction=None,
        # )

        # ref_shape_item = None
        # LOGGER.debug('Created item: {}'.format(ref_shape_item))
        #
        # try:
        #     add_shape_to_items(selected_items, ref_shape_item,
        #                        replace_shape=self.replace_shape)
        #     select_items(selected_items, replace=True)
        # except Exception as e:
        #     traceback.print_exc()
        #     LOGGER.error(e)

    def update_shape_from_last_selected(self, transforms: List):
        """Update Selected items' shapes from the last item's shape."""
        LOGGER.debug('Updating shapes...')

        if not transforms:
            LOGGER.error('Select at least one item first.')
            return False
        items = transforms
        shape_ref_item = transforms[-1]
        if len(transforms) > 1:
            items = transforms[:-1]

        LOGGER.debug(f'items: {items}')
        LOGGER.debug(f'shape_ref_item: {shape_ref_item}')
        update_items_shape(items, shape_ref_item,
                           replace_shape=self.replace_shape,
                           scale=self.scale_vec)

    def update_shape_from_selected_vertices(self):
        """
        Update shape from selected vertices (Selection Order Sensitive).
        TODO - Debug statiblity Issue.
        """
        raise RuntimeError('Temporarily disabled for stability issue.')
        # curve_from_vertices(transform_ref=self.controller_holder.get(),
        #                     components_selection=get_ordered_selected_items(),
        #                     delete_original_shapes=self.replace_shape)

    def rig_transforms(self, transforms):
        """Rig Select transforms."""
        rig_items(transforms,
                  shape_preset=self.shape_preset,
                  add_nulls=True,
                  direction=self.aim_axis,
                  scale=None,
                  rig_mode=self.rig_mode,
                  auto_color=self.auto_color)

    def orient_transforms(self, transforms):
        """
        aim first selected item toward second selected item with an optional
        third item as an up object
        """
        reorient_items(transforms,
                       aim_axis=self.aim_axis,
                       up_axis=self.up_axis,
                       auto_up_axis=self.auto_up_axis)

    @undoable
    def rig_curves(self, curves: List[Transform], base_name: str):
        if not curves:
            raise ValueError(f'Expected curves, got: {curves}')
        LOGGER.info(f'Rigging {len(curves)} curves...')
        for curve in curves:
            rig_curve(curve,
                      shape_preset=self.shape_preset,
                      add_nulls=self.add_nulls,
                      base_name=base_name,
                      direction=self.aim_axis,
                      scale=self.scale,
                      rig_mode=self.rig_mode,
                      auto_color=self.auto_color,
                      naming_convention=self.ui_naming_convention)

    def create_ik_chain_from_curve(self, curves):
        """
        Create Ik Chain From Curve.

        Creates a complete ik spline rig from a single curve,
        using any given amount of joints.
        """
        joints_amount = self.joints_amount
        up_object = self.up_object
        joints_radius = self.joints_radius

        if joints_amount < 1:
            raise ValueError('Please provide a positive amount.')

        if not curves:
            raise ValueError(f'Expected curves, got: {curves}')

        LOGGER.debug(f'creating a {joints_amount} joints chain')
        create_ik_chain_from_curve(int(joints_amount),
                                   curve=curves[0],
                                   up_object=up_object,
                                   radius=joints_radius)

    def mirror_ffd(self, lattices):
        if lattices:
            if not len(lattices) > 1:
                LOGGER.error("Please select at least 2 lattices")
                return False

            source_lattice = lattices[0]
            for dest_lattice in lattices[1:]:
                MirrorFfd(source_lattice, dest_lattice,
                          mirror_axis=self.aim_axis)

    def generate_items_from_ffd(self, ffd, base_name: str):
        created_items = rig_ffd(ffd,
                                axis=self.right_to_left_axis,
                                shape_aspect=self.shape_preset,
                                add_nulls=self.add_nulls,
                                auto_skin=self.auto_skin,
                                auto_rig=self.auto_rig,
                                auto_color=self.auto_color,
                                rig_mode=self.rig_mode,
                                base_name=base_name)
        if not created_items:
            raise RuntimeError('No items created during rig_ffd!')

    @undoable
    def create_from_components(self, base_name):
        if not self.transform_type:
            raise ValueError(f'Expected a transform_type got: '
                             f'{self.transform_type}')

        LOGGER.info(f'base_name: {base_name}')
        if base_name:
            loops = self.center_selection_seq
            ups = self.ups_selection_seq
            if len(loops) != len(ups):
                LOGGER.warning('More Centers than Ups provided.')
            max_amount = len(loops)
            if len(ups) > len(loops):
                max_amount = len(ups)

            for i in range(max_amount):
                loop = '?'
                if i in range(len(loops)):
                    loop = loops[i]
                up = ''
                if ups:
                    if i in range(len(ups)):
                        up = ups[i]
                LOGGER.debug(f'Center: {loop} || Up: {up}')

            LOGGER.info(f'self.show_local_axes: {self.show_local_axes}')
            placed_items = create_placed_items(
                    items=self.center_selection_seq,
                    transform_type=self.transform_type,
                    shape_type=self.shape_type,
                    shape_preset=self.shape_preset,
                    ups=self.ups_selection_seq,
                    orient=self.auto_orient,
                    aim_axis=self.aim_axis,
                    up_axis=self.up_axis,
                    auto_parent=self.auto_parent,
                    local_axis=self.show_local_axes,
                    name=base_name,
                    item_type=self._get_item_type(),
                    # suffix=self.suffix,
                    mirror_plane=self.mirror_plane,
                    naming_convention=self.ui_naming_convention, )

            LOGGER.debug(f'self.controller.auto_rig: {self.auto_rig}')
            if self.auto_rig:
                LOGGER.debug(f"{SPACE}Auto_rigging {len(placed_items)} "
                             f"placed_items...")
                controllers = rig_items(
                        placed_items,
                        shape_preset=self.shape_preset,
                        add_nulls=self.add_nulls,
                        # base_name=base_name,
                        direction=self.aim_axis,
                        scale=1,
                        rig_mode=self.rig_mode,
                        auto_color=self.auto_color,
                        naming_convention=self.ui_naming_convention,
                        reparent=True)

                LOGGER.debug('controllers:')
                for controller in controllers:
                    LOGGER.debug(f'{SPACE}- {controller}')

                if controllers:
                    if self.auto_color:
                        LOGGER.debug('Applying auto_color ...')
                        set_auto_color(controllers)
                    return True
    # endregion

    # region Private Methods
    def _get_item_type(self):
        if self.transform_type and not self.shape_type:
            return self.transform_type
        elif self.shape_type:
            if self.shape_type == 'nurbsCurve':
                return 'controller'
            else:
                return self.shape_type
        else:
            return None
    # endregion
