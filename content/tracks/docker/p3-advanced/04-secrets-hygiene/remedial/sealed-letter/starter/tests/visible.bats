load /opt/dojo/facts

@test "no step of the image mentions the key" {
    run image_history
    refute_output --partial "seal.key"
    refute_output --partial "dojo-fake-seal"
}
