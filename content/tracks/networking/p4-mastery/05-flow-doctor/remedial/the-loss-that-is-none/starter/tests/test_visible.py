from mtr import Finding, diagnose, parse

REPORT = """
HOST: laptop              Loss%   Snt   Last   Avg  Best  Wrst StDev
  1.|-- 192.168.0.1        0.0%   100    0.5   0.6   0.4   2.1   0.2
  2.|-- core.isp.net      60.0%   100   11.0  11.2  10.9  15.0   0.7
  3.|-- shop.example       0.0%   100   12.1  12.4  11.8  30.2   2.0
"""


def test_a_router_that_is_busy():
    assert diagnose(parse(REPORT)) == [Finding("harmless", 2, "2 (core.isp.net) limits its answers")]
