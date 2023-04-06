import pymel.core as pm

from smks_core.logging import LOGGER

from smks_core.utils.maya.axes import show_local_axes

from smks_core.rigging.pymonk.pymonk_enum import PymonkEnum
from smks_core.rigging.pymonk.maya_limb.pymel_limb_attributes import \
    AttributesEnum
from smks_core.rigging.pymonk.maya_limb.builders.guide_builders\
    .base_guide_builder import BaseGuideBuilder


class GuideBuilder(BaseGuideBuilder):

    def __init__(self, pymel_limb, limb_settings):
        super(GuideBuilder, self).__init__(pymel_limb, limb_settings)
        self.name_args = {'core_name': self.limb_name, 'side': self.side_name}
        self.naming_args = dict(self.name_args)
        self.naming_args['naming_convention'] = self.naming_convention

        self._guides = []

        # if True, the created curve will be periodic (closed curve).periodic
        # mode may raise an error if all the given guides have the same
        # coordinates.

    @property
    def root_guides(self):
        return self.root.get_guides()

    @property
    def root_guide(self):
        root_guides = self.root_guides
        if len(root_guides) > 1:
            raise IndexError('Expected a single root_guide, got {}'.format(
                len(root_guides)))
        return root_guides[0]

    @property
    def parent_guide_joints(self):
        return self.parent_pymel_limb.get_guide_joints()

    @property
    def parent_last_guide_joint(self):
        LOGGER.debug('Returning self.parent_guide_joints: {}'.format(
            self.parent_guide_joints))
        parent_last_guide_joint = self.parent_guide_joints[-1]
        LOGGER.debug('Returning parent_last_guide_joint: {}'.format(
            parent_last_guide_joint))
        return parent_last_guide_joint

    @property
    def guide_joints(self):
        return self.pymel_limb.get_connected_elements(
            AttributesEnum.GUIDE_JOINTS)

    @property
    def radius(self):
        return self.pymel_limb.radius.get()

    @property
    def parent_radius(self):
        return self.parent_pymel_limb.radius.get()

    def _get_parent_limb_guide_joint(self):
        """
        :return: best parent's guide_joint, usually, last_guide_joint
        :rtype: Pymel instance of parent limb guide_joint node
        """
        if not self.parent_pymel_limb:
            return None
        if self.parent_pymel_limb.otherType.get() == PymonkEnum.ROOT:
            return self.guide_joints_grp
        else:
            return self.parent_last_guide_joint

    def _get_default_split_position(self, i, splits_amount):
        """
        Calculate split position base on guide index, splits amount on the
        limb, limb direction, limb up direction and base limb position.
        :return: split 3d position
        :rtype: list
        """
        LOGGER.debug('Calculating split_position for {}..'.format(
            self.name_args))
        LOGGER.debug('self.direction: {}'.format(self.direction))
        LOGGER.debug('self.up_direction: {}'.format(self.up_direction))
        LOGGER.debug('self.base_position: {}'.format(
            self.base_position))

        split_position = [
            (dir_ * self.length * (i + 1) / splits_amount) + _base +
            (up_ * .02 * self.length)
            for dir_, up_, _base
            in zip(self.direction, self.up_direction,
                   self.base_position)]
        LOGGER.debug('split_position: {}'.format(split_position))
        return split_position

    @staticmethod
    def _get_guide_memory(guides_memory, i):
        try:
            return guides_memory[i]
        except IndexError as e:
            LOGGER.warning(str(e))
            return None

    def _get_split_position(self, i, splits_amount, guide_memory=None):
        """
        Get split guide position either from optional guide_memory's world
        position, or based on the split guide index and the amount of splits in
        the limb.
        :param i: split index
        :type i: int
        :param splits_amount: amount of splits in the limb
        :type splits_amount: int
        :param guide_memory: optional maya transform node
        :type guide_memory: pm.nt.Transform, pm.nt.Joint
        :return: 3d vector
        :rtype: list
        """
        if guide_memory:
            LOGGER.info(f'Getting split_guide position from guide_memory'
                        f' {guide_memory}...')
            return pm.xform(guide_memory, q=True, ws=True, t=True)
        else:
            LOGGER.info(f'Getting default split_guide position...')
            return self._get_default_split_position(i, splits_amount)

    def _create_guide_joints(self):
        guides = self.split_guides
        guides.insert(0, self.base_guide)
        # if self.ik_fk == 1 or self.pymel_limb.label == PymonkEnum.SOLE:
        #     guides.append(self.tip_guide)
        LOGGER.info('Creating joints for guides: {}'.format(guides))
        for i, guide in enumerate(guides):
            LOGGER.info('{}'.format(guide))
            if i:
                parent = self.guide_joints[-1]
            else:
                parent = self._get_parent_limb_guide_joint()
            pm.select(parent, replace=True)
            joint = self._create_guide_joint(
                str(i + 1), parent=parent,
                pymonk_type=AttributesEnum.GUIDE_JOINTS)
            joint.radius.set(self.pymel_limb.radius.get())
            show_local_axes(joint)
            # self.pymel_limb.connect_multi_element(joint,
            #                                       AttributesEnum.GUIDE_JOINTS)
            # if not ((self.ik_fk == 1 or
            #          self.pymel_limb.otherType.get() == PymonkEnum.SOLE)
            #         and guide == self.tip_guide):
            pm.pointConstraint(guide, joint)

            # orient guide_joint
            sign = -1 if guide == self.tip_guide else 1
            pm.aimConstraint(self.guides[i + sign], joint,
                             aimVector=[sign * _ for _ in self.aim_vector],
                             upVector=self.up_vector,
                             worldUpType='object',
                             worldUpObject=self.up_guide)
            joint.t.set(lock=True)
            joint.r.set(lock=True)
            joint.s.set(lock=True)
            joint.v.set(lock=True)

    def _restore_guides_position(self):
        splits = self.split_guides
        split_joints = self.split_guide_joints

        if len(self.guides) > 1:

            splits_amount = len(splits) + 1
            try:
                guides_memory = self.guides_memory
            except AttributeError as e:
                LOGGER.warning(str(e))
                guides_memory = []

            LOGGER.info('Restoring guide position and guide_joint radius...')
            for i, (split_guide, split_joint) in enumerate(
                    zip(splits, split_joints)):
                split_guide.radius.set(0.75)

                guide_memory = self._get_guide_memory(guides_memory, i)
                split_position = self._get_split_position(i, splits_amount,
                                                          guide_memory)

                pm.xform(split_guide, ws=True, t=split_position)
                if guide_memory:
                    guide_memory_shape = guide_memory.getShape()
                    LOGGER.info(
                        f'Restoring split_joint {split_joint} radius from '
                        f'guide_memory shape {guide_memory_shape}.')
                    split_joint.radius.set(guide_memory_shape.localScaleX.get())

    def _create_guides(self):
        """
        Create guides for as many segments as limb has + 1 for the tip guide
        """
        super(BaseGuideBuilder, self)._create_guides()

        if len(self.guides) > 1:
            self._create_guide_curve()

            if self.limb_type == PymonkEnum.SOLE:
                poly_plane = self._create_plane(vertices=4)
            else:
                poly_plane = self._create_plane()
            self.up_guide.radius.set(0.25)

            for i, split_guide in enumerate(self.split_guides):
                split_guide.radius.set(0.75)
                pm.geometryConstraint(poly_plane, split_guide)

    def build(self):
        """
        Create one or more guides from limb_loc stored data
        """
        self._pre_create()
        self._create_guides()
        self._create_guide_joints()
        self._create_guide_controllers()
        self._restore_guides_position()

    def delete(self):
        pass
