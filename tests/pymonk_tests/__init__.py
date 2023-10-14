import sys

SMKS_CORE_PATH = r'C:\Work\scripts\smks'
MAYA_TOOLS_PATH = r'C:\Work\scripts\maya_tools'
for path in (SMKS_CORE_PATH, MAYA_TOOLS_PATH):
    if path not in sys.path:
        sys.path.append(path)
