load /opt/dojo/facts

@test "the worker runs the same image as the web server" {
    run compose_jq '[.services.web.image, .services.worker.image] | join(" ")'
    assert_output "ghcr.io/dojo-example/postcards:1.4.0 ghcr.io/dojo-example/postcards:1.4.0"
}
