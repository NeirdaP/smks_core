import pymel.core as pm

from smks_core.logging import LOGGER

from smks_core.utils.maya.xforms import (get_local_normalized_vector,
                                         get_distance_between_items)

from smks_core.rigging.pymonk.limbs.maya_limbs.maya_limb_model_manager import (
    MayaLimbModelManager)
from smks_core.rigging.pymonk.limbs.maya_limbs.pymel_limbs.pymel_limb_decorators import \
    unlock_model
from smks_core.rigging.pymonk.limbs.maya_limbs.pymel_limbs.pymel_limb_exceptions import \
    (NoGuidesError, BaseGuideError, TipGuideError, UpGuideError,
     NotDeletedError, )
from smks_core.rigging.pymonk.limbs.settings import LimbSettingsManager

from smks_core.rigging.rigging_node_types import RiggingNodeTypes


class MayaLimbGuidesManager(MayaLimbModelManager):

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    @property
    def guide_builder(self):
        return self._guide_builder

    def unparent_child_limbs(self):
        """
        un-parent every child to prevent them from being deleted
        :return:
        :rtype:
        """
        for child in self.children:
            try:
                pm.parent(child.base_guide, self.guides_grp)
            except (NoGuidesError, BaseGuideError) as e:
                LOGGER.warning(str(e))

    def store_limb_directions(self):
        """
        Calculate current direction and up_direction normalized vectors and
        store them in their respective PymelLimb attributes
        """
        model = self.model
        if not isinstance(model, self._LIMB_MODEL_TYPE):
            raise TypeError(f'Expected a PymelLimb, got {model} (type: '
                            f'{type(model)})')
        base_guide = self.base_guide

        try:
            tip_guide = self.tip_guide
        except TipGuideError:
            tip_guide = None

        try:
            up_guide = self.up_guide
        except UpGuideError:
            up_guide = None

        if up_guide:
            try:
                self.up_direction = get_local_normalized_vector(base_guide, up_guide)
            except ZeroDivisionError as e:
                LOGGER.warning(str(e))

        if tip_guide:
            try:
                self.direction = get_local_normalized_vector(base_guide, tip_guide)
            except ZeroDivisionError as e:
                LOGGER.warning(str(e))

            self.length = get_distance_between_items(base_guide, tip_guide)

    def delete_guide_elements(self):
        """
        Delete all the guide elements of the given pymel limbs and reset all its
        guides attributes
        """
        DeprecationWarning('Please use BaseGuideBuilder.delete() method '
                           'instead.')
        model = self.model
        if not self.guides:
            raise NoGuidesError(f'Limb {model} does not have any guide to delete.')

        self.unparent_child_limbs()

        stored_matrix = pm.xform(model, q=True, ws=True, m=True)

        # store split guide's matrices
        self.guide_builder.store_split_guides_matrices()

        self.store_limb_directions()

        self.guide_builder.delete()
        self.guide_builder.restore_matrix(stored_matrix)


    @unlock_model
    def set_name(self):
        """
        Compute name based on increment attribute's value and sets self's
        name if any different.
        :return: New name if renamed, else None
        :rtype: str, None
        """
        new_name = self.naming_convention.get_name(
            core_name=self.label, item_type=RiggingNodeTypes.LIMB,
            side=self.side, extra_part='')
        model = self.model
        if model.nodeName() != new_name:
            return pm.rename(model, new_name)
        return None

    def build_guide_elements(self):
        model = self.model
        if self.progress is None:
            self.progress = 0
        LOGGER.info(f'Building {self.label} guides...')
        # limb_settings = self.limb_settings
        limb_settings = LimbSettingsManager.get_from_pymel_limb(model)
        # Create an instance of GuideBuilder
        guide_builder = limb_settings.get_guide_builder(model)

        # Ask the guide_builder to create the guides
        guide_builder.build()
        guide_builder.post_create()
        self.progress += 1
        self.progress_status = f'{self} guides building Done.'

    def build_guides(self, recursive=False):
        self.build_guide_elements()
        self.emit_progress(status='Guide have been successfully built.')
        if recursive:
            for child in self.children:
                child.build_guides(recursive=recursive)

    def delete_guides(self, recursive=False):
        """
        Recursively delete the guides of the given pymel limbs and the guides
        of all its children
        """
        if recursive:
            for child in self.children:
                child.delete_guides(recursive=recursive)
        try:
            self.delete_guide_elements()
        except NoGuidesError:
            pass

    def delete(self, recursive=False):
        """
        Recursively delete all limb's children and self last.
        :param recursive:
        :type recursive:
        :return:
        :rtype:
        """
        if recursive:
            for child in self.children:
                child.delete(recursive=recursive)
        self.delete_guides()
        super().delete()
