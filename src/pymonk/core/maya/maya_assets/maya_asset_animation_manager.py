from typing import Union, Tuple, List

import pymel.core as pm

from smks_core.src.logging.singletons import LOGGER
from smks_core.src.maya.maths.constants import MIRROR_VECTOR
from smks_core.src.linguistics.naming_conventions.sides import SideName
from smks_core.src.maya.nodes.attributes.connections import filter_connection
from smks_core.src.maya.nodes.xforms.utils import flip_anim
from smks_core.src.pymonk.core.assets.asset_extension import AssetExtension

from smks_core.src.pymonk.core.maya.limbs.attributes.limb_attributes import LimbAttribute
from smks_core.src.pymonk.core.maya.limb_tools import get_or_create_mirror_limb
from smks_core.src.pymonk.core.maya.maya_limbs.maya_limb import MayaLimb
from smks_core.src.pymonk.core.maya.maya_limb_models.maya_limb_model import (
    MayaLimbModel)
from smks_core.src.python.maths.vectors.data_formats import Vector3
from smks_core.src.python.object_types import check_type
from smks_core.src.python.time import measure_elapsed_time


class MayaAssetAnimationManager(AssetExtension):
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
        - get_mirror_table(anims, from_side=SupaSide.LEFT,
        attr_filter=(AttributeRegistry.FK_ANIMS, )): Generates a mirror table
        for animation controllers.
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
    @staticmethod
    def get_limb_from_anim(anim, attr_filter=()) -> tuple:
        """
        get limb from anim by following the AttributeRegistry.LIMB_PART_TYPE
        attribute. Optionally filter.
        Args:
            anim:
            attr_filter: optional filter to identify the attribute from the
        limb side (e.g.: AttributeRegistry.FK_ANIMS).

        Returns:
            MayaLimb instance, index
        """
        try:
            attribute = pm.PyNode(f'{anim}.{LimbAttribute.LIMB_PART_TYPE}')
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
        check_type(limb_model, MayaLimbModel)
        return MayaLimb(limb_model), index

    @measure_elapsed_time
    def get_mirror_table(self, anims, from_side=SideName.LEFT,
                         attr_filter=(LimbAttribute.FK_ANIMS,)):
        """
        Get mirror table from given animation controllers.
        If recursive argument is set to True, also runs on every child limb
        with the same side as from_side
        Args:
            anims: animation controllers to mirror
            from_side: Side name from which operate the mirror (example:
            from Left to Right). (str)
            attr_filter: LimbModel attributes names to filter. If the filter is
            not an empty tuple, any anim that is not connected to one of the
            attributes mentioned in the attr_filter is ignored.

        Returns:

        """
        LOGGER.info(f'Getting mirror table from side: {from_side}...')
        mirror_table = {}
        for anim in anims:
            limb, index = self.get_limb_from_anim(
                    anim, attr_filter=[LimbAttribute.FK_ANIMS, ])
            if limb is None and index is None:
                LOGGER.warning(f'anim controller {anim} if not in the '
                               f'attr_filter {attr_filter} list and will be '
                               f'ignored.')
                continue
            check_type(limb, MayaLimb)
            if limb.is_sided:
                if limb.side == from_side:
                    mirror_limb = get_or_create_mirror_limb(limb)
                    if mirror_limb:
                        mirror_anim = mirror_limb.fk_anims[index]
                        mirror_table[anim] = mirror_anim
                    else:
                        mirror_table[anim] = None
            else:
                mirror_table[anim] = anim
            limb.progress.run_progress_handlers()
        return mirror_table

    @measure_elapsed_time
    def flip_anims_from_table(self, mirror_table,
                              mirror_t_vector: Vector3=MIRROR_VECTOR,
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
            self.asset.root.progress.run_progress_handlers()
        return result

    @measure_elapsed_time
    def mirror_anims_from_table(
            self,
            mirror_table: dict,
            mirror_t_vector: Vector3=MIRROR_VECTOR,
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
            self.asset.root.run_progress_handlers()
        return result
