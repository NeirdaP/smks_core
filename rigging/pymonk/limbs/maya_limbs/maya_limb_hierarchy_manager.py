from smks_core.logging import LOGGER, Indent
from smks_core.rigging.pymonk.limbs.maya_limbs._abstract_maya_limb import \
    _AbstractMayaLimb
from smks_core.rigging.pymonk.limbs.maya_limbs.pymel_limbs.pymel_limb_decorators import \
    unlock_pymel_limb, unlock_model
from smks_core.rigging.pymonk.settings.pymonk_enum import PymonkEnum


class MayaLimbHierarchyManager(_AbstractMayaLimb):
    """
    Class that controls a Maya PymelLimb's hierarchy (considered a model)
    """
    @classmethod
    def _recursively_get_root_limb(cls, limb):
        """
        Recursively return the highest limbs of type root of the chain
        (Bottom-up method)
        :param limb:
        :type limb:
        :return:
        :rtype:
        """
        if limb.model is None and limb.type == PymonkEnum.ROOT:
            return limb
        else:
            return cls._recursively_get_root_limb(limb.parent_limb)

    def __init__(self, model=None, limb_settings=None, parent=None):
        super(MayaLimbHierarchyManager, self).__init__(
            model=model, limb_settings=limb_settings)
        if parent:
            self.set_parent(parent)

    @property
    def root(self):
        """
        :return: root maya limbs
        :rtype: MayaLimb
        """
        return self._recursively_get_root_limb(self)

    @classmethod
    def _recursive_get_highest_index(cls, limb, indent=0):
        """
        Return the highest index among limbs and its children's global index
        value.
        :param limb: pymel limbs
        :type limb: PymelLimb
        :param indent: logging indentation value
        :type indent: int
        :return: highest global_index found in limbs and all of its children.
        :rtype: int
        """
        ind = Indent(indent)
        LOGGER.debug(f'{ind.nt()}Getting highest index from {limb}...')
        global_index = limb.global_index.get()
        LOGGER.debug(f'{ind.nt(1)}{limb}.global_index: {global_index}')
        indexes = [global_index, ]
        for child in limb.get_children():
            indexes.append(cls._recursive_get_highest_index(child,
                                                            indent=indent + 1))
        LOGGER.debug(f'{ind.nt(1)}indexes: {indexes}')
        return max(indexes)

    def _get_max_global_index(self):
        root_limb = self.root
        LOGGER.debug(f'root_limb: {root_limb}')
        if root_limb:
            max_global_index = self._recursive_get_highest_index(root_limb)
            LOGGER.debug(f'max_global_index: {max_global_index}')
            return max_global_index
        else:
            return 0

    def _get_next_global_index(self):
        root = self.root
        if root:
            children = root.get_children(ad=True)
            LOGGER.debug(f'children: {children}')
            min_global_index = len(children)
            max_global_index = self._get_max_global_index()
            LOGGER.debug(f'min_global_index: {min_global_index}')
            LOGGER.debug(f'max_global_index: {max_global_index}')
            if max_global_index < min_global_index:
                raise IndexError(f'Expected a minimum global index of '
                                 f'{min_global_index}, got {max_global_index}')
            next_global_index = max_global_index + 1
            LOGGER.debug(f'next_global_index: {next_global_index}')
            return next_global_index
        else:
            return 0

    @unlock_model
    def set_parent(self, parent):
        return self.model.setParent(parent.model)
