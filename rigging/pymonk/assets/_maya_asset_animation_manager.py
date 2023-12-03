import pymel.core as pm

from smks_core.logging import LOGGER

from smks_core.rigging.pymonk.settings.pymonk_enum import PymonkEnum

from smks_core.rigging.pymonk.limbs.maya_limbs.model.model_attributes import (
    AttributesEnum as Ae)

from smks_core.rigging.pymonk.assets._maya_asset_structure_manager import (
    _MayaAssetStructureManager)
from smks_core.utils.python.decorators import measure_elapsed_time


class _MayaAssetAnimationManager(_MayaAssetStructureManager):
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    def get_limb_from_anim(self, anim):
        attribute = f'{anim}.{Ae.LIMB_PART_TYPE}'
        connections = pm.listConnections(attribute, p=True)
        connections_amount = len(connections)
        assert connections_amount, (f'Expected only one connection from '
                                    f'{attribute}, got {connections_amount}: '
                                    f'{connections}.')
        connection = connections[0]
        index = connection.index()
        limb_model = connection.node()
        assert isinstance(limb_model, self._LIMB_MODEL_TYPE)
        return self._LIMB_TYPE(model=limb_model), index

    @staticmethod
    def switch_anim_xforms(original_anim, mirror_anim=None):
        original_matrix = pm.xform(original_anim, q=True, ws=False, matrix=True)
        mirror_matrix = pm.xform(mirror_anim, q=True, ws=False, matrix=True)

        pm.xform(original_anim, ws=False, matrix=mirror_matrix)
        pm.xform(mirror_anim, ws=False, matrix=original_matrix)


    @staticmethod
    def switch_anims_xforms(original_anims, mirror_anims=()):
        anims_amount = len(original_anims)
        mirror_anims_amount = len(mirror_anims)
        assert mirror_anims_amount == anims_amount, (
            f'Expected the same amount of animation controllers on both sides, '
            f'got: {anims_amount} original_anims and {mirror_anims_amount} '
            f'mirror_anims.')

    @staticmethod
    def mirror_center_anim(anim, mirror_t_vector=(-1, 1, 1),
                           mirror_r_vector=(1, -1, -1)):
        """
        :param anim:
        :param mirror_t_vector: vector to apply to translations (tuple)
        :param mirror_r_vector: vector to apply to rotations (tuple)
        :return:
        """
        kwargs = {'objectSpace': True}
        for kwarg, vector in (('t', mirror_t_vector), ('ro', mirror_r_vector)):
            _kwargs = {kwarg: True}
            _kwargs.update(kwargs)
            value = pm.xform(anim, q=True, **_kwargs)
            negative_value = [a * b for a, b in zip(value, vector)]
            _kwargs[kwarg] = negative_value
            pm.xform(anim, **_kwargs)

    @measure_elapsed_time
    def get_mirror_table(self, anims, from_side=PymonkEnum.LEFT):
        """
        Get mirror table from given animation controllers.
        If recursive argument is set to True, also runs on every child limb
        with the same side as from_side
        :param anims: animation controllers to mirror
        :param from_side: Side name from which operate the mirror (example:
        from Left to Right). (str)
        """
        mirror_table = {}
        for anim in anims:
            limb, index = self.get_limb_from_anim(anim)
            assert isinstance(limb, self._LIMB_TYPE)
            if limb.is_sided:
                if limb.side == from_side:
                    mirror_limb = limb.get_mirror_limb()
                    if mirror_limb:
                        mirror_anim = mirror_limb.fk_anims[index]
                        mirror_table[anim] = mirror_anim
                    else:
                        mirror_table[anim] = None
            else:
                mirror_table[anim] = anim
        return mirror_table

    def mirror_anim(self, anim, mirror_anim, mirror_t_vector=(-1, 1, 1),
                    mirror_r_vector=(1, -1, -1)):
        if not mirror_anim:
            LOGGER.warning(f'{anim} has no mirror_anim and will be ignored.')
            return 0
        if anim == mirror_anim:
            self.mirror_center_anim(anim, mirror_t_vector=mirror_t_vector,
                                    mirror_r_vector=mirror_r_vector)
            return 1
        else:
            self.switch_anim_xforms(anim, mirror_anim)
            return 1

    @measure_elapsed_time
    def mirror_anims_from_table(self, mirror_table, mirror_t_vector=(-1, 1, 1),
                                mirror_r_vector=(1, -1, -1)):
        """
        :param mirror_table:  (dict)
        :param mirror_t_vector: mirror_t_vector: vector to apply to centered
        anims translations (tuple)
        :param mirror_r_vector: mirror_r_vector: vector to apply to centered 
        anims rotations (tuple)
        :return: 
        """
        assert isinstance(mirror_table, dict), (
            f'Expected a dict mirror table, got: {mirror_table} of '
            f'type({type(mirror_table)}).')
        result = 0
        for anim, mirror_anim in mirror_table.items():
            result += self.mirror_anim(anim, mirror_anim,
                             mirror_t_vector=mirror_t_vector,
                             mirror_r_vector=mirror_r_vector)
            self.run_progress_handlers()
        return result
