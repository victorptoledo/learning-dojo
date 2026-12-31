load /opt/dojo/devops

@test "only programs on this machine can send" {
    run yaml agent.yaml '.receivers.otlp.protocols | "\(.grpc.endpoint) \(.http.endpoint)"'
    assert_output "127.0.0.1:4317 127.0.0.1:4318"
}
