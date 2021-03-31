import maya.cmds as cmds


def dependencies_of(objects):
    dependencies = []
    visited = set()
    for obj in objects:
        stack = [obj]
        while stack:
            current = stack.pop(0)
            if current in visited:
                continue
            visited.add(current)
            connections = cmds.listConnections(current, d=False, s=True)
            if connections:
                dependencies += connections
                for connection in connections:
                    if connection not in visited:
                        stack.append(connection)
    return dependencies
