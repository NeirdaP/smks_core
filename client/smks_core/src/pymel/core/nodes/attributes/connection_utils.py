import pymel.core as pm


def list_connections(attribute: str,
                     connections: bool=False,
                     destination: bool=True,
                     exact_type: bool=True,
                     full_node_name: bool=True,
                     plugs: bool=False,
                     shapes: bool=False,
                     skip_conversion_nodes: bool=False,
                     source: bool=True,
                     node_type: str | None=None):
    return pm.listConnections(attribute,
                              connections=connections,
                              destination=destination,
                              exactType=exact_type,
                              fullNodeName=full_node_name,
                              plugs=plugs,
                              shapes=shapes,
                              skipConversionNodes=skip_conversion_nodes,
                              source=source,
                              type=node_type or '')
