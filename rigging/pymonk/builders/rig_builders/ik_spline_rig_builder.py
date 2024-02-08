import pymel.core as pm

from smks_core.logging import LOGGER

from smks_core.rigging.pymonk.builders.rig_builders._base_ik_spline_rig_builder\
    import _BaseIkSplineRigBuilder


class SpineIkSplineRigBuilder(_BaseIkSplineRigBuilder):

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
        assert amount == 3, (f'Expected 3 extended_skin_joints, got {amount}: '
                             f'{extended_skin_joints}.')
        # ignore mid extended skin joint for now
        settings = [[(extended_skin_joints[0], None),
                     (extended_skin_joints[2], None)]]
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

    def _get_tangent_sys_attr(self, end, blend_value=0.25):
        """

        Args:
            end (bool): 0 for start, 1 for end.

        Returns:

        """
        return super()._get_tangent_sys_attr(end, blend_value=blend_value)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.limb_labels = ('belt', 'belly', 'chest')

    def build(self):
        super().build()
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

