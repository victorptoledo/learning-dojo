load /opt/dojo/devops

# section NAME: the lines of one section of the service file, without spaces around =
section() {
    awk -v want="[$1]" '/^\[/ { inside = ($0 == want); next } inside' notes.service.j2 | sed 's/ *= */=/; s/ *$//'
}

@test "five named tasks with the right modules, in order" {
    run yaml site.yml '[.[0].tasks[] | select(.name) | keys[] | select(startswith("ansible."))] | join(" ")'
    assert_output "ansible.builtin.user ansible.builtin.file ansible.builtin.copy ansible.builtin.template ansible.builtin.service"
    run yaml site.yml '.[0].tasks | length'
    assert_output 5
}

@test "a user that cannot log in" {
    run yaml site.yml '.[0].tasks[0]."ansible.builtin.user" | "\(.name) \(.system) \(.shell)"'
    assert_output "notes true /usr/sbin/nologin"
}

@test "the program belongs to root" {
    run yaml site.yml '.[0].tasks[1]."ansible.builtin.file" | "\(.path) \(.state) \(.owner)"'
    assert_output "/opt/notes directory root"
    run yaml site.yml '.[0].tasks[2]."ansible.builtin.copy" | "\(.src) \(.dest) \(.owner)"'
    assert_output "notes.js /opt/notes/notes.js root"
}

@test "modes are texts" {
    run yaml site.yml '.[0].tasks | [.[1]."ansible.builtin.file".mode, .[2]."ansible.builtin.copy".mode, .[3]."ansible.builtin.template".mode] | tojson'
    assert_output '["0755","0644","0644"]'
}

@test "the service is described, started and enabled" {
    run yaml site.yml '.[0].tasks[3]."ansible.builtin.template" | "\(.src) \(.dest)"'
    assert_output "notes.service.j2 /etc/systemd/system/notes.service"
    run yaml site.yml '.[0].tasks[4]."ansible.builtin.service" | "\(.name) \(.state) \(.enabled)"'
    assert_output "notes started true"
}

@test "a change restarts it, and only a change" {
    run yaml site.yml '[.[0].tasks[] | [.notify // []] | flatten | join(",")] | join("|")'
    assert_output "||restart notes|restart notes|"
    run yaml site.yml '.[0].handlers | map(select(.name == "restart notes"))[0]."ansible.builtin.systemd_service" | "\(.name) \(.state) \(.daemon_reload)"'
    assert_output "notes restarted true"
}

@test "the port is a variable" {
    run yaml site.yml '.[0].vars.notes_port'
    assert_output 3000
    run section Service
    assert_line "Environment=PORT={{ notes_port }}"
}

@test "the service runs with few rights and comes back" {
    run section Service
    for line in "User=notes" "ExecStart=/usr/bin/node /opt/notes/notes.js" "Restart=on-failure" "NoNewPrivileges=true" "ProtectSystem=strict" "StateDirectory=notes"; do
        assert_line "$line"
    done
}

@test "when it starts" {
    run section Unit
    assert_line --regexp '^Description=.+'
    assert_line "After=network-online.target"
    run section Install
    assert_line "WantedBy=multi-user.target"
}
