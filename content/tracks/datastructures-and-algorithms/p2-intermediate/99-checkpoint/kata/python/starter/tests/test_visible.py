from build_planner import BuildPlanner


def test_the_example_of_the_readme():
    plan = BuildPlanner()
    plan.add_task("compile", 30)
    plan.add_task("test", 60, ["compile"])
    plan.add_task("docs", 20, ["compile"])
    plan.add_task("package", 10, ["test", "docs"])
    assert plan.order() == ["compile", "docs", "test", "package"]
    assert plan.earliest_finish("test") == 90
    assert plan.total_time() == 100
    assert plan.critical_path() == ["compile", "test", "package"]
    assert plan.affected_by("compile") == ["docs", "package", "test"]
    assert plan.find_cycle() is None
