from smks_core.logging import LOGGER

import pymel.core as pm

from smks_core.rigging.pymonk.limbs.maya_limbs.model.maya_limb_model import \
    MayaLimbModel
from smks_core.rigging.pymonk.limbs.settings.limb_settings import LimbSettings
from smks_core.rigging.pymonk.pymonk_exceptions import (MirrorPymelLimbError,
                                                        NoGuidesError,
                                                        GuidesMismatchError)
from smks_core.rigging.pymonk.limbs.maya_limbs.pymel_limbs.\
    pymel_limb_properties import item_limb_property

from smks_core.utils.maya.axes import show_local_axes

from smks_core.rigging.pymonk.limbs.maya_limbs.model.model_attributes import AttributesEnum
from smks_core.rigging.pymonk.builders.guide_builders._base_guide_builder \
    import _BaseGuideBuilder


class MouthGuideBuilder(_BaseGuideBuilder):

    def __init__(self, model, limb_settings):
        assert isinstance(model, MayaLimbModel), (
            f'Expected a model of type MayaLimbModel, got: {model} of type: '
            f'{type(model)}.')
        assert isinstance(limb_settings, LimbSettings), (
            f'Expected limb_settings of type LimbSettings, got: '
            f'{limb_settings} of type: {type(limb_settings)}.')
        super().__init__(model, limb_settings)
        self.name_args = {'core_name': self.label, 'side': self.side_name}
        self._guides = []

        # if True, the created curve will be periodic (closed curve).periodic
        # mode may raise an error if all the given guides have the same
        # coordinates.

    base_guide = item_limb_property(AttributesEnum.BASE_GUIDE, None)

    @property
    def root_guides(self):
        return self.root.get_guides()

    def mirror_limb_guides(self, mirror_pymel_limb, mirror_vector=(-1, 1, 1), custom_shapes=False):
        pymel_limb = self.pymel_limb
        if mirror_pymel_limb == pymel_limb:
            raise MirrorPymelLimbError(f'Expected a mirror_pymel_limb different from pymel_limbs ('
                                       f'{pymel_limb}), got {mirror_pymel_limb}.')
        auto_mirror = mirror_pymel_limb.auto_mirror.get()
        if not auto_mirror:
            LOGGER.info(f'mirror_pymel_limb {mirror_pymel_limb} has auto_mirror {auto_mirror} and '
                        f'will be ignored.')
            return
        try:
            source_guides = pymel_limb.get_guides_for_placement()
        except NoGuidesError as e:
            LOGGER.warning(str(e))
            source_guides = []
        destination_guides = mirror_pymel_limb.get_guides_for_placement()
        source_guides_amount = len(source_guides)
        destination_guides_amount = len(destination_guides)
        if source_guides_amount != destination_guides_amount:
            raise GuidesMismatchError(
                f'source {source_guides_amount} and destination '
                f'{destination_guides_amount} guides do not have the same '
                f'amount.')
        for source_guide, destination_guide in zip(source_guides,
                                                   destination_guides):
            LOGGER.debug(f'Mirroring source_guide: {source_guide} -> '
                         f'destination_guide: {destination_guide}')

            source_position = pm.xform(source_guide, q=True, ws=True, t=True)
            pm.xform(destination_guide, ws=True, t=[a * b for a, b in zip(
                source_position, mirror_vector)])
            destination_guide.radius.set(source_guide.radius.get())

        source_guide_joints = pymel_limb.get_guide_joints()
        destination_guide_joints = mirror_pymel_limb.get_guide_joints()
        for source_guide_joint, destination_guide_joint in zip(
                source_guide_joints, destination_guide_joints):
            destination_guide_joint.radius.set(source_guide_joint.radius.get())
            if custom_shapes:
                source_shape = source_guide_joint.getShape()
                dest_shape = destination_guide_joint.getShape()
                if source_shape and dest_shape:
                    self._mirror_nurbs_curve(source_shape, dest_shape)

    @property
    def root_guide(self):
        root_guides = self.root_guides
        if len(root_guides) > 1:
            raise IndexError(f'Expected a single root_guide, got '
                             f'{len(root_guides)}')
        return root_guides[0]

    # @property
    # def guide_joints(self):
    #     return self.pymel_limb.get_connected_elements(
    #         AttributesEnum.GUIDE_JOINTS)

    @property
    def radius(self):
        return self.pymel_limb.radius.get()

    @property
    def parent_radius(self):
        return self.parent_pymel_limb.radius.get()

    def _create_guide_joints(self):
        guides = self.split_guides
        guides.insert(0, self.base_guide)
        for i, guide in enumerate(guides):
            if i:
                parent = self.guide_joints[-1]
            else:
                parent = self._get_parent_limb_guide_joint()
            pm.select(parent, replace=True)
            joint = self._create_guide_joint(i, parent=parent)
            joint.radius.set(self.pymel_limb.radius.get())
            show_local_axes(joint)
            pm.pointConstraint(guide, joint)

            joint.t.set(lock=True)
            joint.s.set(lock=True)
            joint.v.set(lock=True)

    def build(self):
        """
        Create one or more guides from limb_loc stored data
        """
        super().build()
        self._restore_guides_position()
        # self._check_distance_between_guides()
