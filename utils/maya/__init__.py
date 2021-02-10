import maya.cmds as cmds


def dependencies_of(objects):
    dependencies = []
    for obj in objects:
        stack = [obj]
        while stack:
            current = stack.pop(0)
            connections = cmds.listConnections(current, d=False, s=True)

            if connections:
                for connection in connections:
                    if connection not in dependencies:
                        dependencies.append(connection)
                        stack.append(connection)
    return dependencies
