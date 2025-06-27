import pymel.core as pm

from smks_core.src.logging.singletons import LOGGER

from smks_core.src.pymonk.core.maya.builders.rig_builders.\
    _base_ik_spline_rig_builder import _BaseIkSplineRigBuilder


class SpineIkSplineRigBuilder(_BaseIkSplineRigBuilder):
    def __init__(self, limb):
        super().__init__(limb)
        self.limb_labels = ('belt', 'belly', 'chest')

    # Public property
    @property
    def default_stretch_blender(self):
        # should the stretch ratio be active (1.0) or not (0.0) by default
        return self.limb.stretch_amount_attr

    # Static methods
    @staticmethod
    def _check_joints_amount(extended_skin_joints):
        amount = len(extended_skin_joints)
        assert amount == 4, (f'Expected 4 extended_skin_joints, got: {amount} '
                             f'({extended_skin_joints})')

    @staticmethod
    def _get_settings_from_joints(extended_skin_joints, blend_skin_joints):
        amount = len(extended_skin_joints)
        assert amount == 4, (f'Expected 4 extended_skin_joints, got {amount}: '
                             f'{extended_skin_joints}.')
        # ignore mid extended skin joint for now
        settings = [[(extended_skin_joints[0], None),
                     (extended_skin_joints[-1], None)]]
        return settings, None

    # Private instance methods
    def _connect_leader_anim_nulls(self, start_blend_joint=None,
                                   end_blend_joint=None):
        """
        Parent constrain the start and end tangent nulls with the fk_anims 1
        and 2.
        Args:
            start_blend_joint:
            end_blend_joint:

        Returns:

        """
        settings = (self.start_tangent_null, self.end_tangent_null)

        axis = self.limb.abs_aim_axis_name

        for end, null in enumerate(settings):
            bend_sys_attr = self._get_tangent_sys_attr(end, blend_value=0.333)
            tangent_value_attr = self._get_tangent_value_attr(
                self.straight_length_attr, bend_sys_attr, end)

            label = self.segment_labels[end]
            divided_tangent_value_attr_name = self._get_quotient_attr(
                    str(tangent_value_attr), str(self.root.global_scale_attr),
                    f'{label}_global_scale_divided')
            divided_tangent_value_attr = pm.PyNode(
                    divided_tangent_value_attr_name)

            LOGGER.info(f'Connecting tangent_value_attr: {tangent_value_attr}')
            LOGGER.info(f'into > {null}.t{axis}')
            pm.connectAttr(divided_tangent_value_attr,
                           pm.PyNode(f'{null}.t{axis}'))

    def _constraint_first_leader_anim_null(self, first_leader_anim_null):
        pm.parentConstraint(self.limb.skin_joints[0],
                            first_leader_anim_null, mo=True)

    def _connect_extreme_anim_nulls(self):
        anims = self.limb.bend_extreme_anims
        nulls = self.bend_extreme_anim_nulls
        for i, (anim, null) in enumerate(zip(anims, nulls)):
            LOGGER.info(f'null: {null}')
            parent = anim.getParent().getParent()
            LOGGER.info(f'parent: {parent}')
            assert null == parent
            matrix = pm.xform(anim, q=True, ws=True, matrix=True)
            connected_null = self._create_null(extra_part=f'{i}_connected',
                                               parent=null,
                                               matrix=matrix)
            pm.parent(anim, connected_null)
            pm.connectAttr(self.limb.fk_anims[1].t, connected_null.t)
            pm.connectAttr(self.limb.fk_anims[1].r, connected_null.r)
            pm.connectAttr(self.limb.fk_anims[1].s, connected_null.s)
