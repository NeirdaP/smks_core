from pathlib import Path
from typing import List, Dict

from smks_core.src.exceptions import DeprecatedDeformerDataError
from smks_core.src.smks_utils.logging import print_list
from smks_core.src.maya.core.nodes.dg.deformers.skin_clusters.enums import (
    SkinClusterArg)
from smks_core.src.smks_utils.python.dicts import print_dict
from smks_core.src.smks_utils.files import get_json_content
from smks_core.src.smks_utils.python import check_type, force_type


class DeformerWeightsData:
    """
    Enumeration of all the key used to represent deformer weights data for
    json exports and imports.
    """
    WEIGHTS = 'weights'
    NAME = 'name'
    TYPE = 'type'
    INFLUENCES = 'influences'
    MAXIMUM_INFLUENCES = "maxInfluences"
    OBEY_MAX_INFLUENCES = "maintainMaxInfluences"


class DeformerData:
    def __init__(self, deformer_data=None):
        """
        Initialize DeformerData object.

        Args:
            deformer_data (dict): Dictionary containing deformer data.

        Raises:
            AssertionError: If deformer_data is not a dictionary.

        Properties:
            name (str): Name of the deformer.
            weights (list): List of weights. converts json string key dict
            into integer keys automatically using the _get_valid_dict() method.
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
        self._max_influences: int = 1
        self._obey_max_influences: bool = True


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
    def weights(self) -> Dict[int, Dict[int, float]]:
        return self._weights

    @weights.setter
    def weights(self, weights_dict: Dict[str, Dict[str, float]]):
        try:
            check_type(weights_dict, dict, 'weights_dict')
        except TypeError as e:
            raise DeprecatedDeformerDataError(str(e))
        self._weights = self._get_valid_dict(weights_dict)

    @property
    def type(self) -> str:
        return self._type

    @type.setter
    def type(self, deformer_type: str):
        check_type(deformer_type, str, 'deformer_type')
        self._type = deformer_type

    @property
    def influences(self) -> List[str]:
        return self._influences

    @influences.setter
    def influences(self, influences: List[str]):
        check_type(influences, (list, tuple), 'influences')
        self._influences = influences

    @property
    def maximum_influences(self) -> int:
        return self._max_influences

    @maximum_influences.setter
    def maximum_influences(self, max_influences: int):
        self._max_influences = max_influences

    @property
    def obey_max_influences(self) -> bool:
        return self._obey_max_influences

    @obey_max_influences.setter
    def obey_max_influences(self, maintain_max_influences: bool):
        self._obey_max_influences = maintain_max_influences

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
        self.type = input_dict[DeformerWeightsData.TYPE]

        # depending on the origin of the data, it is either labelled
        # "influences" (plural - skin weights exports)
        # or "influence" (singular - skinCluster command).
        _influences = input_dict.get(DeformerWeightsData.INFLUENCES, None)
        _influence = input_dict.get(SkinClusterArg.INFLUENCE, None)
        self.influences = _influences if _influences else _influence

        # depending on the origin of the data (new skinCluster creation
        # from another geometry's skinCluster node), input_dict may or may not
        # contain skin_weights.
        _weights = input_dict.get(DeformerWeightsData.WEIGHTS, None)
        if _weights:
            self.weights = _weights

        _obey_max_influences = input_dict.get(
                DeformerWeightsData.OBEY_MAX_INFLUENCES, None)
        if _obey_max_influences:
            self.obey_max_influences = _obey_max_influences

        _max_influences = input_dict.get(DeformerWeightsData.MAXIMUM_INFLUENCES,
                                         None)
        if _max_influences:
            self.maximum_influences = _max_influences

    @staticmethod
    def _get_valid_dict(
            input_dict: Dict[str, Dict[str, float]]) \
            -> Dict[int, Dict[int, float]]:
        """
        Convert all str index keys from the dict into int index keys. This
        is necessary because json forces all stored dict keys to str type.
        Args:
            input_dict: dict of skinCluster weights with string vertex and
            influence indices.

        Returns:
            A valid dict similar to input_dict but with integer keys instead of
            strings.
        """
        valid_dict = {}
        for vertex_index, vertex_data_dict in input_dict.items():
            vertex_index_int = force_type(vertex_index, int)
            check_type(vertex_data_dict, dict, 'vertex_data_dict')

            valid_vertex_data_dict = {}

            for influence_index, weight_float in vertex_data_dict.items():
                influence_index_int = force_type(influence_index, int)
                check_type(weight_float, float, 'weight')
                valid_vertex_data_dict[influence_index_int] = weight_float

            valid_dict[vertex_index_int] = valid_vertex_data_dict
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


def get_deformers_weights_data_from_json_file(file_path: Path) -> list:
    """
    Turn the raw json file content list into a list of DeformerData instances
    (allowing to check conformity on the fly and access more easily to its
    content).
    Args:
        file_path (str): json file path

    Returns (list):

    """
    return get_json_content(file_path)
