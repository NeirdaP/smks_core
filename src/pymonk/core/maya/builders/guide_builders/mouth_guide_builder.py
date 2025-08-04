# Maya - Pymel
import pymel.core as pm

# Core
from smks_core.src.logging.singletons import LOGGER
from smks_core.src.python.maths.vectors.data_formats import Vector3

# Core - Maya
from smks_core.src.maya.maths.constants import MIRROR_VECTOR

from smks_core.src.maya.nodes.dag.shapes.tools import mirror_nurbs_curve
from smks_core.src.maya.nodes.xforms.local_rotation_axes import show_local_axes

# Pymonk - Core
from smks_core.src.pymonk.core.exceptions.limb_models import (
    MirrorLimbModelError)
from smks_core.src.pymonk.core.exceptions.limbs.guides import (
    NoGuidesError, GuidesMismatchError)

# Pymonk - Core - Maya
from smks_core.src.pymonk.core.maya.builders.guide_builders.\
    orifice_guide_builder import OrificeGuideBuilder
from smks_core.src.pymonk.core.maya.limb_part_tools.guide_joints.set import (
    reset_left_handed_joint)
from smks_core.src.pymonk.core.maya.maya_limb_models.properties import (
    item_limb_property)
from smks_core.src.pymonk.core.maya.limbs.attributes.limb_attributes import (
    LimbAttribute)


class MouthGuideBuilder(OrificeGuideBuilder):

    def __init__(self, limb):
        super().__init__(limb)
        self._guides = []

        # if True, the created curve will be periodic (closed curve).periodic
        # mode may raise an error if all the given guides have the same
        # coordinates.

    base_guide = item_limb_property(LimbAttribute.BASE_GUIDE, None)

    # region Property
    @property
    def root_guides(self):
        return self.root.guides

    @property
    def root_guide(self):
        root_guides = self.root_guides
        if len(root_guides) > 1:
            raise IndexError(f'Expected a single root_guide, got '
                             f'{len(root_guides)}')
        return root_guides[0]

    @property
    def split_guides(self):
        return self.limb.split_guides
    # endregion

    # region Public Methods
    def build(self):
        """
        Create one or more guides from limb_loc stored data
        """
        super().build()
        # self._restore_guides_position()
        # self._check_distance_between_guides()

    def mirror_limb_guides(self, mirror_limb,
                           mirror_vector: Vector3=MIRROR_VECTOR,
                           custom_shapes=False):
        limb = self.limb
        if mirror_limb == limb:
            raise MirrorLimbModelError(f'Expected a mirror_pymel_limb '
                                       f'different from limb ({limb}), got '
                                       f'{mirror_limb}.')
        auto_mirror = mirror_limb.auto_mirror.get()
        if not auto_mirror:
            LOGGER.info(f'mirror_pymel_limb {mirror_limb} has '
                        f'auto_mirror {auto_mirror} and will be ignored.')
            return
        try:
            source_guides = limb.get_guides_for_placement()
        except NoGuidesError as e:
            LOGGER.warning(str(e))
            source_guides = []
        destination_guides = mirror_limb.get_guides_for_placement()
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

        source_guide_joints = limb.guide_joints
        destination_guide_joints = mirror_limb.guide_joints
        for source_guide_joint, destination_guide_joint in zip(
                source_guide_joints, destination_guide_joints):
            destination_guide_joint.radius.set(source_guide_joint.radius.get())
            if custom_shapes:
                source_shape = source_guide_joint.getShape()
                dest_shape = destination_guide_joint.getShape()
                if source_shape and dest_shape:
                    mirror_nurbs_curve(source_shape, dest_shape)
    # endregion

    # region Private Methods
    def _create_guide_joints(self):
        guides = self.split_guides
        guides.insert(0, self.base_guide)
        for i, guide in enumerate(guides):
            if i:
                parent = self.guide_joints[-1]
            else:
                parent = self._get_parent_limb_guide_joint()
            pm.select(parent, replace=True)

            joint = self._create_guide_joint(i, parent=parent,
                                             rotate_order=self.rotate_order)
            joint.radius.set(self.radius)
            show_local_axes(joint)
            pm.pointConstraint(guide, joint)

            if self.is_valid_left_handed:
                reset_left_handed_joint(joint)
            joint.t.set(lock=True)
            joint.s.set(lock=True)
            joint.v.set(lock=True)
            # lock_joint_xforms(joint)  # use this if rotation not needed
    # endregion
