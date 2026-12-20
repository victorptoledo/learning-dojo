# Napkin Math

The previous lesson ended with the latency table: a cache hit costs about a nanosecond, a round
trip in a data centre half a millisecond, a round trip across the Atlantic over a hundred. Those
numbers are only useful if you use them before you write the code. In this kata you turn the
table into a small estimator: add up the cost of a plan, print it in units a person reads at a
glance, and find the step that dominates. Then you use it to see why 200 small queries are slow
although each one is fast. Press **Enter** to create the kata folder and open it.
