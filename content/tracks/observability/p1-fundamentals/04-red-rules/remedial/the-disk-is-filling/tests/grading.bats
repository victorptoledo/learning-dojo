load /opt/dojo/devops

@test "the last two rules read the first two" {
    run rule disk.rules.yml instance:disk_used:max '.expr'
    assert_output --partial "instance_mountpoint:disk_used:ratio"
    refute_output --partial "node_filesystem"
    run rule disk.rules.yml instance:disks_full_soon:count '.expr'
    assert_output --partial "instance_mountpoint:disk_avail_bytes:predict_24h"
    refute_output --partial "node_filesystem"
}
