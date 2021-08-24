from functools import wraps

from six import string_types as basestring
import maya.cmds as cmds
import pymel.core as pm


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


def cmds_compatibility(func):
    """
    This decorator make your function compatible with maya.cmds
    It converts str parameters into PyNode
    beware to kwargs which are not yet converted to PyNode
    beware if you have str parameters you don't want to convert
    """
    @wraps(func)
    def new_func(*args, **kwargs):
        new_args = []
        has_str = False
        print(args)
        for arg in args:
            if isinstance(arg, basestring):
                new_args.append(pm.PyNode(arg))
                has_str = True
            elif isinstance(arg, (list, tuple)):
                has_str = any(isinstance(a, basestring) for a in arg)
                new_args.append([pm.PyNode(a) if isinstance(a, basestring) else a for a in arg])
            else:
                new_args.append(arg)

        print(new_args)
        if has_str:
            result = func(*new_args, **kwargs)
            if isinstance(result, pm.PyNode):
                return str(result)
            elif isinstance(result, list):
                return [str(child) if isinstance(child, pm.PyNode) else child for child in result]
        return func(*new_args, **kwargs)
    return new_func
