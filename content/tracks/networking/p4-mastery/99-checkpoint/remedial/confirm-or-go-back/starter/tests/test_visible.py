from router import Router


def test_locked_out():
    now = [0.0]
    router = Router({"mtu": "1500", "ssh": "on"}, clock=lambda: now[0], check=lambda config: [])
    router.delete("ssh")
    assert router.diff() == ["- ssh on"]
    assert router.commit("safer", minutes=5) == 1
    assert router.running == {"mtu": "1500"}
    now[0] = 300
    assert router.running == {"mtu": "1500", "ssh": "on"}
    assert router.history == [(2, "not confirmed"), (1, "safer"), (0, "start")]
