from aging import Job, run

JOBS = [Job("small", 0, 1, 1), Job("big", 0, 4, 3)]


def test_the_important_job_goes_first():
    assert run(JOBS, aging=0) == ["big", "big", "big", "big", "small"]


def test_waiting_helps():
    assert run(JOBS, aging=1) == ["big", "big", "big", "small", "big"]
