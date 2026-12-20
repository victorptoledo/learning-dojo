from memdiet import Node, Reading


def test_a_reading_has_no_instance_dict():
    assert not hasattr(Reading("t1", 0, 1.5), "__dict__")


def test_a_node_knows_its_path():
    root = Node("root")
    leaf = Node("leaf", Node("branch", root))
    assert leaf.path() == "root/branch/leaf"
