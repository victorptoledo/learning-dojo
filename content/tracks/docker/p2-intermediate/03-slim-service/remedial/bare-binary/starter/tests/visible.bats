load /opt/dojo/facts

@test "has at most 10 MB" {
    size=$(image_size_mb)
    [ "$size" -le 10 ] || fail "the image has $size MB"
}
