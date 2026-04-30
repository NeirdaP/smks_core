import pytest

from smks_core.src.maya.core.nodes.dag.transforms.enums import MayaXform
from smks_core.src.maya.core.nodes.rigging_enums import RigDagType
from smks_core.src.maya.core.nodes.type_utils import get_transform_type

@pytest.mark.parametrize("rig_dag_type", list(RigDagType))
def test_get_transform_type(rig_dag_type: RigDagType):
    transform_type = get_transform_type(rig_dag_type)
    assert transform_type in MayaXform
