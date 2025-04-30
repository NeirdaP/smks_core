"""
This code snippet defines a custom Maya node that adds two float inputs and
produces an output. It includes the following components:

Custom Node Class: Inherits from MPxNode. It has attributes for inputs and
outputs, a compute method to perform the computation, and an initialize method
to set up the node attributes.
Initialization and Uninitialization Functions: Used to register and deregister
the custom node with Maya.
Creator Method: Returns a new instance of the custom node class.
To use this custom node in Maya, you would compile it as a plugin, load it into
Maya, and create an instance of your custom node in the node editor or through
Python/MEL scripting.
"""

import maya.api.OpenMaya as om
import maya.api.OpenMayaMPx as ompx

# Constants for the node
PLUGIN_NAME = "CustomAddNode"
PLUGIN_ID = om.MTypeId(
    0x87000)  # Change this to a unique number for your plugin


# Custom node class
class CustomAddNode(ompx.MPxNode):
    # Class attributes for input and output attributes
    aInput1 = om.MObject()
    aInput2 = om.MObject()
    aOutput = om.MObject()

    def __init__(self):
        ompx.MPxNode.__init__(self)

    def compute(self, plug, data):
        if plug == CustomAddNode.aOutput:
            # Get the values of the input attributes
            input1 = data.inputValue(CustomAddNode.aInput1).asFloat()
            input2 = data.inputValue(CustomAddNode.aInput2).asFloat()

            # Calculate the output
            output_value = input1 + input2

            # Set the output value
            output_handle = data.outputValue(CustomAddNode.aOutput)
            output_handle.setFloat(output_value)
            data.setClean(
                plug)  # Mark the plug as clean, indicating the computation is done

    @classmethod
    def initialize(cls):
        # Define the input attributes
        numeric_attr = om.MFnNumericAttribute()
        cls.aInput1 = numeric_attr.create("input1", "in1",
                                          om.MFnNumericData.kFloat, 0.0)
        cls.aInput2 = numeric_attr.create("input2", "in2",
                                          om.MFnNumericData.kFloat, 0.0)

        # Define the output attribute
        cls.aOutput = numeric_attr.create("output", "out",
                                          om.MFnNumericData.kFloat, 0.0)
        numeric_attr.storable = False  # Output attributes are usually not storable

        # Add attributes to the node
        cls.addAttribute(cls.aInput1)
        cls.addAttribute(cls.aInput2)
        cls.addAttribute(cls.aOutput)

        # Define attribute dependencies
        cls.attributeAffects(cls.aInput1, cls.aOutput)  # Input 1 affects output
        cls.attributeAffects(cls.aInput2, cls.aOutput)  # Input 2 affects output


# Functions to initialize and uninitialize the plugin
def initializePlugin(plugin):
    plugin_fn = ompx.MFnPlugin(plugin)
    plugin_fn.registerNode(PLUGIN_NAME, PLUGIN_ID, CustomAddNode.creator,
                           CustomAddNode.initialize, ompx.MPxNode.kDependNode)


def uninitializePlugin(plugin):
    plugin_fn = ompx.MFnPlugin(plugin)
    plugin_fn.deregisterNode(PLUGIN_ID)


# Class method to create an instance of the custom node
@classmethod
def creator(cls):
    return cls()
