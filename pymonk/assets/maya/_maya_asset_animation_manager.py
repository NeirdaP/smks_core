from typing import Union, Tuple, List

import pymel.core as pm

from smks_core.logging import LOGGER
from smks_core.maya.naming_conventions.constants import (
    DEFAULT_NAMING_CONVENTION_NAME)
from smks_core.maya.nodes.attributes.connections import filter_connection
from smks_core.maya.nodes.xforms.tools import flip_anim
from smks_core.pymonk.assets.maya.limbs.extended_maya_limb import (
    ExtendedMayaLimb)
from smks_core.pymonk.assets.maya.limbs.models.maya_limb_model import (
    MayaLimbModel)
from smks_core.pymonk.assets.maya.limbs.settings.limb_exceptions import (
    AssetNameError)
from smks_core.pymonk.assets.maya.limbs.settings.limb_settings import (
    LimbSettings)
from smks_core.pymonk.assets.maya.limbs.settings.tools import (
    get_root_limb_settings_from_name)

from smks_core.pymonk.enums.pymonk_enum import PymonkEnum

from smks_core.pymonk.assets.maya.limbs.models.attribute_registry import (
    AttributeRegistry as Ar)
from smks_core.python.time import measure_elapsed_time


class _MayaAssetAnimationManager(ExtendedMayaLimb):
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
    def __init__(self, model: MayaLimbModel=None,
                 limb_settings: LimbSettings=None,
                 name: str=None,
                 naming_convention_name: str=DEFAULT_NAMING_CONVENTION_NAME):
        if not model and not limb_settings:
            if not name:
                raise AssetNameError(f'Expected a name, got: {name}')

            limb_settings = get_root_limb_settings_from_name(name)
            LOGGER.info(f'limb_settings: {limb_settings}')
        # else:
        #     _limb_settings = limb_settings

        super().__init__(model=model,
                         limb_settings=limb_settings,
                         parent=None,
                         position=None,
                         naming_convention_name=naming_convention_name)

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
            attribute = pm.PyNode(f'{anim}.{Ar.LIMB_PART_TYPE}')
        except pm.MayaAttributeError:
            return None, None
        connections = pm.listConnections(attribute, p=True)
        connections_amount = len(connections)
        assert connections_amount, (f'Expected only one connection from '
                                    f'{attribute}, got {connections_amount}: '
                                    f'{connections}.')
        connection = connections[0]
        if attr_filter:
            valid = filter_connection(connection, attr_filter)
            if not valid:
                return None, None
        index = connection.index()
        limb_model = connection.node()
        assert isinstance(limb_model, self._LIMB_MODEL_TYPE)
        return self._LIMB_TYPE(model=limb_model), index

    @measure_elapsed_time
    def get_mirror_table(self, anims, from_side=PymonkEnum.LEFT,
                         attr_filter=(Ar.FK_ANIMS,)):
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
                                                  attr_filter=(Ar.FK_ANIMS,))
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

    @measure_elapsed_time
    def flip_anims_from_table(self, mirror_table, mirror_t_vector=(-1, 1, 1),
                              mirror_r_vector=(1, -1, -1)):
        """

        Args:
            mirror_table: dict
            mirror_t_vector:  mirror_t_vector: vector to apply to centered
            anims translations (tuple)
            mirror_r_vector:  mirror_r_vector: vector to apply to centered
            anims rotations (tuple)

        Returns:

        """
        assert isinstance(mirror_table, dict), (f'Expected a dict mirror '
                                                f'table, got: {mirror_table} '
                                                f'of '
                                                f'type({type(mirror_table)}).')
        result = 0
        for anim, mirror_anim in mirror_table.items():
            result += flip_anim(anim, mirror_anim,
                                       mirror_t_vector=mirror_t_vector,
                                       mirror_r_vector=mirror_r_vector)
            self.run_progress_handlers()
        return result

    @measure_elapsed_time
    def mirror_anims_from_table(
            self,
            mirror_table: dict,
            mirror_t_vector: Union[Tuple[int], List[int]]=(-1, 1, 1),
            mirror_r_vector: Union[Tuple[int], List[int]]=(1, -1, -1)) -> int:
        """

        Args:
            mirror_table: dict
            mirror_t_vector: vector to apply to centered
            mirror_r_vector: mirror_r_vector: vector to apply to centered
            anims rotations (tuple)

        Returns:
            Amount of successful items.

        """
        assert isinstance(mirror_table, dict), (
            f'Expected a dict mirror table, got: {mirror_table} of '
            f'type({type(mirror_table)}).')
        result = 0
        for anim, mirror_anim in mirror_table.items():
            result += mirror_anim(anim, mirror_anim,
                             mirror_t_vector=mirror_t_vector,
                             mirror_r_vector=mirror_r_vector)
            self.run_progress_handlers()
        return result
