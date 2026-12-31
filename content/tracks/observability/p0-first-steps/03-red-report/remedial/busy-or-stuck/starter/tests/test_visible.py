from use import Reading, report, use


def test_the_average_hides_the_peak():
    numbers = use([Reading(0, 0, 0), Reading(10, 10, 6), Reading(20, 10, 0)], size=1)
    assert (numbers.average, numbers.peak, numbers.waiting) == (0.5, 1.0, 2.0)


def test_a_full_disk_queue():
    readings = [Reading(0, 100, 3), Reading(10, 138, 4)]
    assert report({"disk": (readings, 4), "cpu": ([Reading(0, 0, 0), Reading(10, 5, 0)], 1)}) == ["disk: full (95% busy, 3.5 waiting)"]
