import json

from smks_core.python.dicts import print_dict
from smks_core.python.json_tools import get_json_content
from smks_core.python.lists import print_list
from smks_core.python.object_types import check_type, force_type


class DeformerWeightsData:
    """
    Enumeration of all the key used to represent deformer weights data for
    json exports and imports.
    """
    WEIGHTS = 'weights'
    NAME = 'name'
    TYPE = 'type'
    INFLUENCES = 'influences'


class DeformerData(object):
    def __init__(self, deformer_data=None):
        """
        Initialize DeformerData object.

        Args:
            deformer_data (dict): Dictionary containing deformer data.

        Raises:
            AssertionError: If deformer_data is not a dictionary.

        Properties:
            name (str): Name of the deformer.
            weights (list): List of weights.
            type (str): Type of the deformer.
            influences (list): List of influences.
            dict (dict): Dict gathering all properties.

        Methods:
            remap_influences: remap the influences property given a remap_dict
        """
        super().__init__()
        self._name = None
        self._weights = None
        self._type = None
        self._influences = None

        if deformer_data:
            self.dict = deformer_data

    @property
    def name(self) -> str:
        return self._name

    @name.setter
    def name(self, deformer_name: str):
        check_type(deformer_name, str, 'deformer_name')
        self._name = deformer_name

    @property
    def weights(self) -> dict:
        return self._weights

    @weights.setter
    def weights(self, weights_dict: dict):
        check_type(weights_dict, dict, 'weights_dict')
        self._weights = self._get_valid_dict(weights_dict)

    @property
    def type(self) -> str:
        return self._type

    @type.setter
    def type(self, deformer_type: str):
        check_type(deformer_type, str, 'deformer_type')
        self._type = deformer_type

    @property
    def influences(self) -> list:
        return self._influences

    @influences.setter
    def influences(self, influences: list):
        check_type(influences, (list, tuple), 'influences')
        self._influences = influences

    @property
    def dict(self):
        return {DeformerWeightsData.NAME: self.name,
                DeformerWeightsData.WEIGHTS: self.weights,
                DeformerWeightsData.TYPE: self.type,
                DeformerWeightsData.INFLUENCES: self.influences}

    @dict.setter
    def dict(self, input_dict):
        check_type(input_dict, dict, 'input_dict')
        self.name = input_dict[DeformerWeightsData.NAME]
        self.weights = input_dict[DeformerWeightsData.WEIGHTS]
        self.type = input_dict[DeformerWeightsData.TYPE]
        self.influences = input_dict[DeformerWeightsData.INFLUENCES]

    @staticmethod
    def _get_valid_dict(input_dict):
        """
        Convert all str index keys from the dict into int index keys.
        Args:
            input_dict:

        Returns:

        """
        print_dict(input_dict, 'input_dict')
        valid_dict = {}
        for vertex_index, vertex_data_dict in input_dict.items():
            vertex_index_int = force_type(vertex_index, int)
            check_type(vertex_data_dict, dict, 'vertex_data_dict')
            valid_dict[vertex_index_int] = vertex_data_dict
            for influence_index, weight_float in vertex_data_dict.items():
                vertex_index_int = force_type(influence_index, int)
                check_type(weight_float, float, 'weight')
                valid_dict[vertex_index_int] = weight_float
        print_dict(valid_dict, 'valid_dict')
        return valid_dict

    def remap_influences(self, remap_dict: dict):
        """
        Remap influences using given remap_dict.
        Args:
            remap_dict:

        """
        check_type(remap_dict, dict, 'remap_dict')
        influences = self.influences
        print_list(influences, 'influences (before remap)')
        print_dict(remap_dict, 'remap_dict')
        self.influences = [remap_dict.get(inf, inf) for inf in influences]
        print_list(self.influences, 'influences (after remap)')


def get_deformers_weights_data_from_json_file(file_path: str) -> list:
    """
    Turn the raw json file content list into a list of DeformerData instances
    (allowing to check conformity on the fly and access more easily to its
    content).
    Args:
        file_path (str): json file path

    Returns (list):

    """
    json_content = get_json_content(file_path)
    print_list(json_content, 'json_content')
    return json_content
