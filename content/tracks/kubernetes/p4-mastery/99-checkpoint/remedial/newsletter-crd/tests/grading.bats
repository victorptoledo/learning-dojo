load /opt/dojo/k8s

CRD="$BATS_TEST_DIRNAME/../crd/newsletters.yaml"

# verdict SPEC [STATUS]: "accepted", or the violations, for a Newsletter with this JSON spec.
verdict() {
    jq -n -r -L "$BATS_TEST_DIRNAME" --argjson spec "$1" --argjson status "${2:-null}" \
        --argjson crd "$(yq -o=json '.' "$CRD")" 'include "schema";
        {apiVersion: "marketing.acme.io/v1", kind: "Newsletter", metadata: {name: "n"}}
        + (if $spec == null then {} else {spec: $spec} end)
        + (if $status == null then {} else {status: $status} end)
        | validate_cr($crd) | if length == 0 then "accepted" else join("; ") end'
}

@test "accepts good newsletters" {
    run verdict '{"topic": "cheese", "frequency": "weekly"}'
    assert_output "accepted"
    run verdict '{"topic": "cheese", "frequency": "daily", "maxItems": 50}' '{"sent": 3, "phase": "Ready"}'
    assert_output "accepted"
}

@test "refuses a newsletter with missing fields" {
    run verdict null
    refute_output "accepted"
    run verdict '{"topic": "cheese"}'
    refute_output "accepted"
    run verdict '{"frequency": "daily"}'
    refute_output "accepted"
}

@test "refuses an unknown frequency and a topic that is not a string" {
    run verdict '{"topic": "cheese", "frequency": "hourly"}'
    refute_output "accepted"
    run verdict '{"topic": 7, "frequency": "daily"}'
    refute_output "accepted"
}

@test "maxItems is an integer from 1 to 50" {
    for n in 0 51 2.5 '"10"'; do
        run verdict "{\"topic\": \"cheese\", \"frequency\": \"daily\", \"maxItems\": $n}"
        refute_output "accepted"
    done
    run verdict '{"topic": "cheese", "frequency": "monthly", "maxItems": 1}'
    assert_output "accepted"
}

@test "refuses a field nobody declared" {
    run verdict '{"topic": "cheese", "frequency": "daily", "maxitems": 5}'
    assert_output --partial "unknown field"
}

@test "prints Frequency and Age" {
    run yq '[.spec.versions[0].additionalPrinterColumns[] | .name + "=" + .jsonPath + ":" + .type] | join(" ")' "$CRD"
    assert_output "Frequency=.spec.frequency:string Age=.metadata.creationTimestamp:date"
}

@test "the view role can only read newsletters" {
    run get manifests ClusterRole newsletters-view '[.rules[] | "\(.apiGroups | join(",")):\(.resources | join(",")):\(.verbs | sort | join(","))"] | join(" ")'
    assert_output "marketing.acme.io:newsletters:get,list,watch"
}

@test "the role is aggregated into view" {
    run get manifests ClusterRole newsletters-view '.metadata.labels["rbac.authorization.k8s.io/aggregate-to-view"]'
    assert_output "true"
}
