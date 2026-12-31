load /opt/dojo/facts

@test "the bakery becomes healthy" {
    run container_health
    assert_output "healthy"
}
