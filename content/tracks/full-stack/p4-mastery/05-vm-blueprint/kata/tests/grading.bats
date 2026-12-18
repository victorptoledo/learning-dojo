load /opt/dojo/devops

@test "the module declares its variables and outputs" {
    run tf_variables .
    assert_output "app
app_port
domain
environment
size
ssh_keys"
    run tf_outputs .
    assert_output "files
hostname
machine"
}

@test "the playbook is one play for web, run as root" {
    run yaml site.yml 'length'
    assert_output 1
    run yaml site.yml '.[0] | "\(.hosts) \(.become)"'
    assert_output "web true"
}

@test "every task uses an idempotent module, never shell, command or raw" {
    run yaml site.yml '[.[0].tasks[] | keys[] | select(test("(^|\\.)(shell|command|raw)$"))] | length'
    assert_output 0
    run yaml site.yml '[.[0].tasks[] | select(.name == null)] | length'
    assert_output 0
}

@test "nginx is installed with apt, with a fresh package index" {
    run yaml site.yml '.[0].tasks[] | select(."ansible.builtin.apt") | ."ansible.builtin.apt" | "\(.name) \(.state) \(.update_cache)"'
    assert_output "nginx present true"
}

@test "the site is templated and enabled, and both notify the handler" {
    run yaml site.yml '.[0].tasks[] | select(."ansible.builtin.template") | "\(."ansible.builtin.template".src) \(."ansible.builtin.template".dest) \(.notify)"'
    assert_output "nginx.conf.j2 /etc/nginx/sites-available/app.conf reload nginx"
    run yaml site.yml '.[0].tasks[] | select(."ansible.builtin.file") | ."ansible.builtin.file" | "\(.src) \(.dest) \(.state)"'
    assert_output "/etc/nginx/sites-available/app.conf /etc/nginx/sites-enabled/app.conf link"
    run yaml site.yml '.[0].tasks[] | select(."ansible.builtin.file") | .notify'
    assert_output "reload nginx"
}

@test "nginx is started and enabled, and a handler reloads it" {
    run yaml site.yml '.[0].tasks[] | select(."ansible.builtin.service") | ."ansible.builtin.service" | "\(.name) \(.state) \(.enabled)"'
    assert_output "nginx started true"
    run yaml site.yml '.[0].handlers[] | select(.name == "reload nginx") | ."ansible.builtin.service" | "\(.name) \(.state)"'
    assert_output "nginx reloaded"
}

@test "the nginx template proxies to the app on the host's name" {
    run grep -E 'server_name[[:space:]]+\{\{ *inventory_hostname *\}\};' nginx.conf.j2
    assert_success
    run grep -E 'proxy_pass[[:space:]]+http://127\.0\.0\.1:\{\{ *app_port *\}\};' nginx.conf.j2
    assert_success
    run grep -E 'proxy_set_header[[:space:]]+Host[[:space:]]+\$host;' nginx.conf.j2
    assert_success
}
