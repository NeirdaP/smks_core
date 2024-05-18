from maya.api import OpenMaya as om


def get_dag_path_from_node_name(node_name):
    # Get the DAG path of the dag node named node_name
    selection_list = om.MSelectionList()
    selection_list.add(node_name)
    dag_path = selection_list.getDagPath(0)
    return dag_path
