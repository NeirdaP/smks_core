# -*- coding: utf-8 -*-
from __future__ import print_function, absolute_import, division

import pymel.core as pm
from pymel.internal.factories import virtualClasses
# import pprint

# -------------------------------------------------------------------------------


class TypedGrp(pm.nt.Transform):
    @classmethod
    def _isVirtual(cls, obj, name):
        """
        obj is either an MObject or an MDagPath, depending on whether this
         class is a subclass of DependNode or DagNode, respectively.
        we use MFnDependencyNode below because it works with either and we
         only need to test attribute existence.
        """
        fn = pm.api.MFnDependencyNode(obj)
        try:
            """
            NOTE: MFnDependencyNode.hasAttribute fails if the attribute does
             not exist, so we have to try/except it.
            the _jointClassID is stored on subclass of CustomJointBase
            """
            test_result = fn.hasAttribute(cls._gen_typeid(cls._typeID))
            print("is virtual class", obj, name, test_result)
            return test_result
        except Exception:
            pass

        print("is not virtual class", obj, name)
        return False

    @classmethod
    def _preCreateVirtual(cls, **kwargs):
        print("precreatevirtual")
        postKwargs = {"a_key": "some_value"}
        return kwargs, postKwargs

    @classmethod
    def _postCreateVirtual(cls, newNode, **kwargs):
        print("postcreatevirtual")
        print("argument recieved in post create virtual", newNode, kwargs)
        """
        argument recieved in post create virtual samplegroup
        {'a_key': 'some_value'}
        add the identifying attribute.
        the attribute name will be set on subclasses of this class
        """
        newNode.addAttr(cls._gen_typeid(cls._typeID), dataType="string")

    @classmethod
    def _gen_typeid(cls, name):
        return u"__vtypeid__{0}".format(name)


class A_GRP(TypedGrp):
    _typeID = 'TYPE_A'


class B_GRP(TypedGrp):
    _typeID = 'TYPE_B'


def main():
    try:
        print("registering virtual class")
        virtualClasses.register(A_GRP, nameRequired=False)

        a_grp1 = A_GRP(name="samplegroup")

        print("newly created nodes, ", a_grp1)
    finally:
        print("unregistering virtual class")
        virtualClasses.unregister(A_GRP)


main()
