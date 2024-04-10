from maya import cmds as cmds


def dependencies_of(objects, level=-1):
    dependencies = []
    visited = set()
    for obj in objects:
        stack = [obj]
        current_level = level
        while stack:
            if current_level == 0:
                break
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
            current_level -= 1
    return dependencies


def dependent_of(objects, level=-1):
    dependencies = []
    visited = set()
    for obj in objects:
        stack = [obj]
        current_level = level
        while stack:
            if current_level == 0:
                break
            current = stack.pop(0)
            if current in visited:
                continue
            visited.add(current)
            connections = cmds.listConnections(current, d=True, s=False)
            if connections:
                dependencies += connections
                for connection in connections:
                    if connection not in visited:
                        stack.append(connection)
            current_level -= 1
    return dependencies
