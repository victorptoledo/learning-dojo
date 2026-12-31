load /opt/dojo/devops

# Applies the old configuration in a new folder and then puts the kata's main.tf there.
migrate() {
    dir=$BATS_TEST_TMPDIR/infra
    mkdir -p "$dir"
    cp "$BATS_TEST_DIRNAME/fixtures/before.txt" "$dir/main.tf"
    terraform -chdir="$dir" init -no-color > /dev/null
    terraform -chdir="$dir" apply -no-color -auto-approve > /dev/null
    cp main.tf "$dir/main.tf"
}

@test "the applied queues are kept" {
    migrate
    run terraform -chdir="$dir" plan -no-color
    assert_success
    refute_output --partial "will be destroyed"
    refute_output --partial "will be created"
    assert_output --partial 'terraform_data.queue["orders"]'
}

@test "after the apply the state has names, with the same inputs" {
    migrate
    terraform -chdir="$dir" apply -no-color -auto-approve > /dev/null
    run terraform -chdir="$dir" state list
    assert_output 'terraform_data.queue["emails"]
terraform_data.queue["invoices"]
terraform_data.queue["orders"]'
    run bash -c "terraform -chdir='$dir' output -json queues | jq -cS ."
    assert_output '{"emails":"acme-emails","invoices":"acme-invoices","orders":"acme-orders"}'
}

@test "removing the first queue now destroys only that one" {
    migrate
    terraform -chdir="$dir" apply -no-color -auto-approve > /dev/null
    run terraform -chdir="$dir" plan -no-color -var 'queues=["emails","invoices"]'
    assert_success
    assert_output --partial "Plan: 0 to add, 0 to change, 1 to destroy."
}
