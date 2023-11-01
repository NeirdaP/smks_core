from smks_core.logging import LOGGER

from smks_core.rigging.pymonk.assets.maya_asset_structure_manager import  (
    MayaAssetStructureManager)

from smks_core.utils.maya.xforms import get_mirror_position
from smks_core.utils.maya.sides import get_mirror_side_name

from smks_core.rigging.pymonk.settings.pymonk_enum import PymonkEnum

from smks_core.rigging.pymonk.limbs.maya_limbs.pymel_limbs.pymel_limb_exceptions import \
    (MissingPymelLimbAttributeError, NoMirrorLimbError, )
from smks_core.rigging.pymonk.limbs.maya_limbs.pymel_limbs.\
    pymel_limb_attributes import AttributesEnum as Ae

from smks_core.utils.python.decorators import measure_elapsed_time


def progress_step(message):
    def _progress_step(func):
        def wrapper(self, *args, **kwargs):
            self.start_progress()
            result = func(self, *args, **kwargs)
            self.end_progress(message)
            return result
        wrapper.__name__ = func.__name__
        wrapper.__doc__ = func.__doc__
        return wrapper
    progress_step.__name__ = _progress_step.__name__
    progress_step.__doc__ = _progress_step.__doc__
    return _progress_step


class MayaAsset(MayaAssetStructureManager):

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    @classmethod
    def _check_mirrored_vector(cls, child_limb, mirror_child_limb, attribute):
        """
        Check if a mirrored vector matches the expected mirror image.

        Args:
            child_limb (Limb): The original limb or object.
            mirror_child_limb (Limb): The mirrored limb or object to compare with.
            attribute (str): The name of the attribute representing the vector.

        Raises:
            ValueError: If the mirrored vector doesn't match the expected mirror image.

        The method compares the vector of the 'child_limb' with the expected mirrored vector
        and raises a ValueError if they are not equal.

        Example:
        If 'child_limb.get_attribute_value(attribute)' returns (1, 2, 3), then
        'mirror_child_limb.get_attribute_value(attribute)' should return (-1, -2, -3).
        If not, a ValueError is raised with a descriptive error message.

        Args:
            child_limb (Limb): The original limb or object.
            mirror_child_limb (Limb): The mirrored limb or object to compare with.
            attribute (str): The name of the attribute representing the vector.

        Raises:
            ValueError: If the mirrored vector doesn't match the expected mirror image.

        """
        source_vector = child_limb.get_attribute_value(attribute)
        mirror_vector = mirror_child_limb.get_attribute_value(attribute)
        expected_vector = tuple([-1 * _ for _ in source_vector])
        if mirror_vector != expected_vector:
            raise ValueError(f'Expected mirror {attribute} {expected_vector} '
                             f'from {source_vector}, got {mirror_vector}.')

    @classmethod
    def _check_mirrored_aim_vector(cls, child_limb, mirror_child_limb):
        cls._check_mirrored_vector(child_limb, mirror_child_limb, Ae.AIM_VECTOR)

    @classmethod
    def _check_mirrored_up_vector(cls, child_limb, mirror_child_limb):
        cls._check_mirrored_vector(child_limb, mirror_child_limb, Ae.UP_VECTOR)

    def add_handler(self, handler):
        """
        Add a handler to the list of handlers associated with this asset.

        Args:
            handler: The handler to be added to the list.
        """
        self.handlers.append(handler)
        LOGGER.info(f'asset {self} now has {len(self.handlers)} handlers:'
                    f' {self.handlers}')

    def remove_handler(self, handler):
        self.handlers.remove(handler)

    @property
    def name(self):
        LOGGER.info('Returning asset_name...')
        asset_name = self.model.asset_name.get()
        LOGGER.info(f'asset_name: {asset_name}')
        return self.get_attribute_value(Ae.ASSET_NAME)

    @name.setter
    def name(self, new_name):
        self.model.asset_name.set(new_name)

    @property
    def parent(self):
        return None

    @property
    def depth(self):
        return self.recursive_get_depth()

    @property
    def background_path(self):
        try:
            return self.get_attribute_value(Ae.BACKGROUND_PATH)
        except MissingPymelLimbAttributeError:
            return None

    @background_path.setter
    def background_path(self, path):
        bg_attr_model = Ae.BACKGROUND_PATH
        try:
            attr = self.get_attribute(bg_attr_model)
        except MissingPymelLimbAttributeError:
            attr = self.add_limb_attribute(bg_attr_model)
            attr = self.get_attribute(bg_attr_model)
        attr.set(path)

    @property
    def background_pos(self):
        try:
            return self.get_attribute_value(Ae.BACKGROUND_POS)
        except MissingPymelLimbAttributeError:
            return None

    @background_pos.setter
    def background_pos(self, path):
        bg_attr_model = Ae.BACKGROUND_POS
        try:
            attr = self.get_attribute(bg_attr_model)
            LOGGER.info(f'attr1: {attr}')
        except MissingPymelLimbAttributeError:
            attr = self.add_limb_attribute(bg_attr_model)
            LOGGER.info(f'attr2: {attr}')
        attr.set(path)

    @property
    def background_scale(self):
        try:
            return self.get_attribute_value(Ae.BACKGROUND_SCALE)
        except MissingPymelLimbAttributeError:
            return None

    @background_scale.setter
    def background_scale(self, pos):
        bg_attr_model = Ae.BACKGROUND_SCALE
        try:
            attr = self.get_attribute(bg_attr_model)
            LOGGER.info(f'attr1: {attr}')
        except MissingPymelLimbAttributeError:
            attr = self.add_limb_attribute(bg_attr_model)
            LOGGER.info(f'attr2: {attr}')
        attr.set(pos)

    def start_progress(self, max_progress=None):
        super().start_progress(self.depth)

    def add_mirror_limb(self, original_limb, mirror_side, original_parent,
                        mirror_vector=(-1, 1, 1)):
        """
        Identify a mirror parent from given original_limb and add a new
        mirror child to it with same settings as original_limb,
        but a mirrored side and position.
        :param original_limb: (MayaLimb)
        :param mirror_side: mirror side name (str)
        :param original_parent: (MayaLimb)
        :param mirror_vector: mirror vector to compute mirror position (
        tuple, list)
        :return: new mirror limb (MayaLimb)
        """
        mirror_parent = original_parent.get_mirror_parent()
        mirror_position = get_mirror_position(item=original_limb.model,
                                              parent=mirror_parent.model,
                                              mirror_vector=mirror_vector)
        child_limb_settings = self.get_limb_settings(original_limb.type)
        global_index = self._get_next_global_index()
        child_limb_settings.global_index = global_index
        child_limb_settings.set_side(mirror_side)
        new_mirror_child = self.add_child_limb(mirror_parent,
                                               child_limb_settings,
                                               position=mirror_position)
        mirror_child = original_limb.get_mirror_limb()
        if mirror_child.model != new_mirror_child.model:
            raise RuntimeError(f'Expected mirror_child: {new_mirror_child}, '
                               f'got: {mirror_child}.')
        return mirror_child

    def mirror(self, limb, mirror_vector=(-1, 1, 1), recursive=False):
        """
        Mirror the children of the given limb along the specified mirror_vector,
        provided a mirror_side can be found for each child. Centered limbs are
        ignored. If recursive is set to True, this operation is performed
        recursively on all children of the limb.

        :param limb: The limb to mirror (self._LIMB_TYPE)
        :param mirror_vector: A 3D vector with one negative value and two positive
                            values. Default is (-1, 1, 1).
        :param recursive: A boolean indicating whether to mirror children recursively.
                         Default is False.
        :return: None
        """
        for child in limb.children:
            side = child.side
            if side in PymonkEnum.MIRROR_SIDES:
                mirror_side = get_mirror_side_name(side)
                if mirror_side:
                    try:
                        mirror_child = child.get_mirror_limb()
                    except NoMirrorLimbError:
                        mirror_child = self.add_mirror_limb(
                            original_limb=child, mirror_side=mirror_side,
                            original_parent=limb, mirror_vector=mirror_vector)
                    mirror_child.symmetries(child)
                    self._check_mirrored_aim_vector(child, mirror_child)
                    self._check_mirrored_up_vector(child, mirror_child)

            if recursive:
                self.mirror(child, mirror_vector=mirror_vector,
                            recursive=recursive)

    @measure_elapsed_time
    @progress_step('Limbs have been successfully mirrored.')
    def mirror_all_limbs(self, mirror_vector=(-1, 1, 1)):
        """Mirror all asset limbs (except those with auto_mirror turned off)."""
        self.mirror(self.root, mirror_vector=mirror_vector, recursive=True)

    @progress_step('Guide have been successfully built.')
    def build_all_guides(self):
        """Build all asset guides."""
        self.root.build_guides(recursive=True)

    @progress_step('Mod has been successfully built.')
    def build_all_mod(self):
        self.root.build_mod(recursive=True)

    @progress_step('Rig has been successfully built.')
    def build_all_rig(self):
        self.root.build_rig(recursive=True)

    @progress_step('Guides have been successfully deleted.')
    def delete_all_guides(self):
        """Delete all asset guides."""
        self.root.delete_guides(recursive=True)

    @progress_step('Mod has been successfully deleted.')
    def delete_all_mod(self):
        self.root.delete_mod(recursive=True)

    @progress_step('Rig has been successfully deleted.')
    def delete_all_rig(self):
        self.root.delete_rig(recursive=True)

    @progress_step('Limbs have been successfully deleted.')
    def delete_all_limbs(self):
        self.root.delete_rig(recursive=True)
        self.root.delete_mod(recursive=True)
        self.root.delete_guides(recursive=True)
        self.root.delete(recursive=True)
