load /opt/dojo/devops

@test "the gateway receives OTLP on both ports" {
    run yaml otelcol.yaml '.receivers.otlp.protocols | "\(.grpc.endpoint) \(.http.endpoint)"'
    assert_output "0.0.0.0:4317 0.0.0.0:4318"
}
