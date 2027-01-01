from autocomplete import Autocomplete


def test_the_example_of_the_readme():
    ac = Autocomplete()
    ac.add("card")
    ac.add("care", 3)
    ac.add("cat", 5)
    ac.add("car", 3)
    assert ac.count_with_prefix("car") == 3
    assert ac.suggest("ca", 3) == ["cat", "car", "care"]
    assert ac.remove("card") is True
    assert ac.node_count == 5
