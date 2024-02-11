import pymel.core as pm

from smks_core.logging import LOGGER

from smks_core.rigging.pymonk.builders.rig_builders._base_ik_spline_rig_builder\
    import _BaseIkSplineRigBuilder


class SpineIkSplineRigBuilder(_BaseIkSplineRigBuilder):

    @staticmethod
    def _check_joints_amount(extended_skin_joints):
        amount = len(extended_skin_joints)
        assert amount == 4, (f'Expected 4 extended_skin_joints, got: {amount} '
                             f'({extended_skin_joints})')

    @staticmethod
    def _get_controls_from_degree(degree):
        """
        Return the amount of Control Vertices for each segment of the limb
        a segment if for instance: shoulder to elbow, elbow to wrist, hip to
        knee, knee to ankle.
        Args:
            degree (int): curve's degree (either 1, 2 or 3)

        Returns (int):
            amount of Control Vertices for each segment of the limb
        """
        if degree == 2:
            return 3
        elif degree == 3:
            return 4
        else:
            raise RuntimeError(f'Expected degree in (2, 3), got: {degree}')

    @staticmethod
    def _get_settings_from_joints(extended_skin_joints, blend_skin_joints):
        amount = len(extended_skin_joints)
        assert amount == 4, (f'Expected 4 extended_skin_joints, got {amount}: '
                             f'{extended_skin_joints}.')
        # ignore mid extended skin joint for now
        settings = [[(extended_skin_joints[0], None),
                     (extended_skin_joints[-1], None)]]
        return settings, None

    # def _create_curve_between_joints(self, start_joint, end_joint, parent=None,
    #                                  spans=2):
    #     """
    #     Override to create 2 spans (5 CVs instead of 4 CVs on a single Span)
    #     Args:
    #         start_joint:
    #         end_joint:
    #         parent:
    #         spans: set to 2 to get 5 CVs. Defaults 1 (4 CVs on a single Span)
    #
    #     Returns:
    #
    #     """
    #     return super()._create_curve_between_joints(start_joint, end_joint,
    #                                                 parent=None, spans=spans)

    # @property
    # def current_length_attr(self):
    #     return pm.PyNode(f'{self.bend_system_grp}.{Ae.CURRENT_LENGTH}')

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
        pm.parentConstraint(self.fk_anims[1], self.start_tangent_null,
                            mo=True)
        pm.parentConstraint(self.fk_anims[2], self.end_tangent_null,
                            mo=True)

        start_null = self.fk_anims[1].getParent()
        end_null = self.fk_anims[2].getParent()

        settings = ((start_null, 1), (end_null, 1))
        axis = self.abs_aim_vector_name

        for end, (null, factor) in enumerate(settings):
            bend_sys_attr = self._get_tangent_sys_attr(end, blend_value=0.333)
            tangent_value_attr = self._get_tangent_value_attr(
                self.current_length_attr, bend_sys_attr, end, signs=(1, 1))
            # pm.connectAttr(tangent_value_attr, pm.PyNode(f'{null}.t{axis}'))

    def _connect_extreme_anim_nulls(self):
        anims = self.bend_extreme_anims
        nulls = self.bend_extreme_anim_nulls
        for i, (anim, null) in enumerate(zip(anims, nulls)):
            LOGGER.info(f'null: {null}')
            parent = anim.getParent().getParent()
            LOGGER.info(f'parent: {parent}')
            assert null == parent
            matrix = pm.xform(anim, q=True, ws=True, matrix=True)
            connected_null = self._create_null(name=f'{i}_connected',
                                               parent=null,
                                               matrix=matrix)
            pm.parent(anim, connected_null)
            pm.connectAttr(self.fk_anims[1].t, connected_null.t)
            pm.connectAttr(self.fk_anims[1].r, connected_null.r)
            pm.connectAttr(self.fk_anims[1].s, connected_null.s)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.limb_labels = ('belt', 'belly', 'chest')

    @property
    def default_stretch_blender(self):
        # should the stretch ratio be active (1.0) or not (0.0) by default
        return self.stretch_amount_attr

    def build(self):
        super().build()
        # self._create_children_anims_anchor()
        # self._connect_extreme_anim_nulls()
