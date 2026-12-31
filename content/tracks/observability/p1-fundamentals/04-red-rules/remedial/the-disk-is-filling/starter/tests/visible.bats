load /opt/dojo/devops

@test "there are four rules" {
    run yaml disk.rules.yml '[.groups[].rules[].record] | sort | join(" ")'
    assert_output "instance:disk_used:max instance:disks_full_soon:count instance_mountpoint:disk_avail_bytes:predict_24h instance_mountpoint:disk_used:ratio"
}
