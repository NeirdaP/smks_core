from maya.api import OpenMaya as om

from smks_core.src.exceptions import SupaException


def get_dag_path_from_node_name(node_name):
    # Get the DAG path of the dag node named node_name
    selection_list = om.MSelectionList()
    selection_list.add(node_name)

    try:
        return selection_list.getDagPath(0)
    except Exception:
        print(str(e))

    try:
        return selection_list.getDependNode(0)
    except Exception as e:
        print(str(e))

    raise SupaException(f"Failed to retrieve Maya node from: {node_name=}.")
