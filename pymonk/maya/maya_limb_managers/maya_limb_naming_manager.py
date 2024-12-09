from typing import Dict

from smks_core.pymonk.limbs.base_limb_extension import BaseLimbExtension


class MayaLimbNamingManager(BaseLimbExtension):
    def __init__(self, limb):
        super().__init__(limb)
        self._name_args = None
        self._naming_args = None

    @property
    def name_args(self) -> Dict[str, str]:
        return self._name_args

    @name_args.setter
    def name_args(self, name_args_dict: dict):
        if self._name_args is None:
            self._name_args = {}
        self._name_args = name_args_dict

    @property
    def naming_args(self) -> Dict[str, str]:
        if self._naming_args is None:
            self._naming_args = {}
        return self._naming_args

    @naming_args.setter
    def naming_args(self, naming_args_dict: dict):
        self._naming_args = naming_args_dict

    def get_name(self, item_type, extra_part: str=None) -> str:
        """

        Args:
            item_type: item type that will define the name suffix
            extra_part: optional extra string to add to the end of the name

        Returns:
            Name based on limb's naming_convention, side and item_type.
        """
        kwargs_extra_part = self.name_args.get('extra_part')
        assert kwargs_extra_part is None, (
            f'Clashing extra_part {extra_part} with already existing '
            f'kwargs_extra_part: {kwargs_extra_part}.')

        kwargs_item_type = self.name_args.get('item_type')
        assert kwargs_item_type is None, (
            f'Clashing item_type {item_type} with already existing '
            f'kwargs_item_type: {kwargs_item_type}.')

        name = self.limb.naming_convention.get_name(item_type=item_type,
                                               extra_part=extra_part,
                                               **self.name_args)
        return name
