import pymel.core as pm

from smks_core.logging import LOGGER

from smks_core.pymonk.enums.pymonk_enum import PymonkEnum

from smks_core.pymonk.limbs.maya_limbs.model.model_attributes import (
    AttributesEnum as Ae)

from smks_core.pymonk.assets._maya_asset_structure_manager import (
    _MayaAssetStructureManager)
from smks_core.python.decorators import measure_elapsed_time


class _MayaAssetAnimationManager(_MayaAssetStructureManager):
    """
    A manager class for handling animation-related operations on Maya assets.

    This class provides methods for managing animation controllers,
    including mirroring animations, flipping animations, and generating
    mirror tables.

    Attributes:
        No public attributes.

    Methods:
        - filter_connection(connection, attr_filter): Filters a connection
        based on given attribute filters.
        - get_limb_from_anim(anim, attr_filter=()): Retrieves limb
        information from an animation controller.
        - switch_anim_xforms(original_anim, mirror_anim=None): Switches the
        transformation of two animation controllers.
        - copy_anim_xforms(original_anim, mirror_anim=None): Copies the
        transformation of one animation controller to another.
        - switch_anims_xforms(original_anims, mirror_anims=()): Switches
        the transformations of multiple animation controllers.
        - mirror_center_anim(anim, mirror_t_vector=(-1, 1, 1),
        mirror_r_vector=(1, -1, -1)): Mirrors the transformation of a center
        animation controller.
        - get_mirror_table(anims, from_side=PymonkEnum.LEFT,
        attr_filter=(Ae.FK_ANIMS, )): Generates a mirror table for
        animation controllers.
        - flip_anim(anim, mirror_anim, mirror_t_vector=(-1, 1, 1),
        mirror_r_vector=(1, -1, -1)): Flips the transformation of an
        animation controller.
        - mirror_anim(anim, mirror_anim, mirror_t_vector=(-1, 1, 1),
        mirror_r_vector=(1, -1, -1)): Mirrors the transformation of an
        animation controller.
        - flip_anims_from_table(mirror_table, mirror_t_vector=(-1, 1, 1),
        mirror_r_vector=(1, -1, -1)): Flips transformations of animation
        controllers based on a mirror table.
        - mirror_anims_from_table(mirror_table, mirror_t_vector=(-1, 1, 1),
        mirror_r_vector=(1, -1, -1)): Mirrors transformations of animation
        controllers based on a mirror table.
    """
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    @staticmethod
    def filter_connection(connection, attr_filter):
        for filter_attr in attr_filter:
            connection_attr_name = connection.attrName()
            LOGGER.info(f'looking if filter_attr ({filter_attr}) == '
                        f'connection_attr_name ({connection_attr_name}).')
            if filter_attr == connection.attrName():
                LOGGER.info('returning True.')
                return True
        LOGGER.info('Connection did not pass the filter. Returning False.')
        return False

    def get_limb_from_anim(self, anim, attr_filter=()) -> tuple:
        """
        get limb from anim by following the Ae.LIMB_PART_TYPE attribute.
        Optionally filter
        :param anim:
        :param attr_filter: optional filter to identify the attribute from the
        limb side (e.g.: Ae.FK_ANIMS).
        :return:
        """
        try:
            attribute = pm.PyNode(f'{anim}.{Ae.LIMB_PART_TYPE}')
        except pm.MayaAttributeError:
            return None, None
        connections = pm.listConnections(attribute, p=True)
        connections_amount = len(connections)
        assert connections_amount, (f'Expected only one connection from '
                                    f'{attribute}, got {connections_amount}: '
                                    f'{connections}.')
        connection = connections[0]
        if attr_filter:
            valid = self.filter_connection(connection, attr_filter)
            if not valid:
                return None, None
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
    def copy_anim_xforms(original_anim, mirror_anim=None):
        original_matrix = pm.xform(original_anim, q=True, ws=False, matrix=True)
        # mirror_matrix = pm.xform(mirror_anim, q=True, ws=False, matrix=True)

        # pm.xform(original_anim, ws=False, matrix=mirror_matrix)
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
    def get_mirror_table(self, anims, from_side=PymonkEnum.LEFT,
                         attr_filter=(Ae.FK_ANIMS, )):
        """
        Get mirror table from given animation controllers.
        If recursive argument is set to True, also runs on every child limb
        with the same side as from_side
        :param anims: animation controllers to mirror
        :param from_side: Side name from which operate the mirror (example:
        from Left to Right). (str)
        :param attr_filter: LimbModel attributes names to filter. If the
        filter is not an empty tuple, any anim that is not connected to one
        of the attributes mentioned in the attr_filter is ignored.
        """
        LOGGER.info(f'Getting mirror table from side: {from_side}...')
        mirror_table = {}
        for anim in anims:
            limb, index = self.get_limb_from_anim(anim,
                                                  attr_filter=(Ae.FK_ANIMS, ))
            if limb is None and index is None:
                LOGGER.warning(f'anim controller {anim} if not in the '
                               f'attr_filter {attr_filter} list and will be '
                               f'ignored.')
                continue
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
            self.run_progress_handlers()
        return mirror_table

    def flip_anim(self, anim, mirror_anim, mirror_t_vector=(-1, 1, 1),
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

    def mirror_anim(self, anim, mirror_anim, mirror_t_vector=(-1, 1, 1),
                    mirror_r_vector=(1, -1, -1)):
        if not mirror_anim:
            LOGGER.warning(f'{anim} has no mirror_anim and will be ignored.')
            return 0
        if anim == mirror_anim:
            # self.mirror_center_anim(anim, mirror_t_vector=mirror_t_vector,
            #                         mirror_r_vector=mirror_r_vector)
            return 0
        else:
            self.copy_anim_xforms(anim, mirror_anim)
            return 1

    @measure_elapsed_time
    def flip_anims_from_table(
            self, mirror_table, mirror_t_vector=(-1, 1, 1),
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
            result += self.flip_anim(anim, mirror_anim,
                                       mirror_t_vector=mirror_t_vector,
                                       mirror_r_vector=mirror_r_vector)
            self.run_progress_handlers()
        return result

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
