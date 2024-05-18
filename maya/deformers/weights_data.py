from smks_core.python.dicts import print_dict
from smks_core.python.json_tools import get_json_content
from smks_core.python.lists import print_list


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
    def __init__(self, deformer_data):
        """
        Initialize DeformerData object.

        Args:
            deformer_data (dict): Dictionary containing deformer data.

        Raises:
            AssertionError: If deformer_data is not a dictionary.

        Attributes:
            name (str): Name of the deformer.
            weights (list): List of weights.
            type (str): Type of the deformer.
            influences (list): List of influences.
        """
        super().__init__()
        assert isinstance(deformer_data, dict), (
            f'Expected dict, got: {deformer_data} of type: '
            f'{type(deformer_data)}')
        self._name = deformer_data.get(DeformerWeightsData.NAME)
        self._weights = deformer_data.get(DeformerWeightsData.WEIGHTS)
        self._type = deformer_data.get(DeformerWeightsData.TYPE)
        self._influences = deformer_data.get(DeformerWeightsData.INFLUENCES)

    @property
    def name(self) -> str:
        return self._name

    @property
    def weights(self) -> dict:
        return self._weights

    @property
    def type(self) -> str:
        return self._type

    @property
    def influences(self) -> list:
        return self._influences

    def remap_influences(self, remap_dict: dict):
        """
        Remap influences using given remap_dict.
        Args:
            remap_dict:

        """
        print_list(self.influences, 'influences (before remap)')
        print_dict(remap_dict, 'remap_dict')
        self._influences = [remap_dict.get(_, _) for _ in remap_dict]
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
    return get_json_content(file_path)
