from smks_core.maya.rigging.deformers.skinning import \
    get_skin_influences_from_xml
from smks_core.python.json_tools import get_json_content
from smks_core.logging import LOGGER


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
        super().__init__()
        assert isinstance(deformer_data, dict)
        self._name = deformer_data.get(DeformerWeightsData.NAME)
        self._weights = deformer_data.get(DeformerWeightsData.WEIGHTS)
        self._type = deformer_data.get(DeformerWeightsData.TYPE)
        self._influences = deformer_data.get(DeformerWeightsData.INFLUENCES)

    @property
    def name(self) -> str:
        return self._name

    @property
    def weights(self) -> list:
        return self._weights

    @property
    def type(self) -> str:
        return self._type

    @property
    def influences(self) -> list:
        return self._influences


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
