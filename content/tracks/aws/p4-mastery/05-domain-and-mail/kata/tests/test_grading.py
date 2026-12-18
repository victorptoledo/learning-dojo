import pytest

from dojo_aws import getatt, iam, outputs, template
from dojo_aws.stack import ACCOUNT, REGION, Stack

DOMAIN = "shop.example.com"
CLOUDFRONT_ZONE = "Z2FDTNDATAQYW2"
PARAMETERS = {"VpcId": "vpc-0a1b2c3d4e5f60718"}
SENDER = f"arn:aws:iam::{ACCOUNT}:role/orders-api"
IDENTITY = f"arn:aws:ses:{REGION}:{ACCOUNT}:identity/{DOMAIN}"


@pytest.fixture(scope="module")
def tpl():
    return template("dns-mail.yaml")


@pytest.fixture(scope="module")
def stack(tpl):
    return Stack(tpl, parameters=PARAMETERS)


def zone(stack, name):
    """The logical id of the hosted zone for `name`."""
    found = [z for z, res in stack.resources_of("AWS::Route53::HostedZone").items()
             if stack.value(res["Properties"].get("Name")).rstrip(".") == name]
    assert len(found) == 1, f"declare one AWS::Route53::HostedZone named {name}"
    return found[0]


def records(stack):
    """Every record of the template, from RecordSets and RecordSetGroups, resolved."""
    found = []
    for res in stack.resources_of("AWS::Route53::RecordSet").values():
        found.append(res["Properties"])
    for res in stack.resources_of("AWS::Route53::RecordSetGroup").values():
        group = res["Properties"]
        for record in group.get("RecordSets", []):
            found.append({"HostedZoneId": group.get("HostedZoneId"), "HostedZoneName": group.get("HostedZoneName"), **record})
    resolved = []
    for record in found:
        value = stack.value(record)
        value["Name"] = str(value.get("Name", "")).rstrip(".")
        resolved.append(value)
    return resolved


def record(stack, zone_id, name, type_, **extra):
    """The one record of `type_` named `name` in the zone, among those matching `extra`."""
    zone_ref = stack.ref(zone_id)
    found = [r for r in records(stack) if r["Name"] == name and r.get("Type") == type_
             and all(r.get(key) == value for key, value in extra.items())]
    assert found, f"add a {type_} record for {name}"
    assert len(found) == 1, f"there should be one {type_} record for {name}{' with ' + str(extra) if extra else ''}"
    assert found[0].get("HostedZoneId") == zone_ref, (
        f"put the {type_} record for {name} in the zone {zone_id} with HostedZoneId: !Ref {zone_id}")
    return found[0]


# ---- hosted zones -----------------------------------------------------------------------

def test_the_domain_has_a_public_zone(stack):
    props = stack.props(zone(stack, DOMAIN))
    assert not props.get("VPCs"), "the public zone is attached to no VPC"


def test_internal_names_live_in_a_private_zone_of_the_vpc(stack):
    props = stack.props(zone(stack, f"internal.{DOMAIN}"))
    assert props.get("VPCs") == [{"VPCId": {"Ref": "VpcId"}, "VPCRegion": {"Ref": "AWS::Region"}}], (
        "attach the private zone to the VpcId parameter in the stack's region")


def test_the_name_servers_are_an_output(tpl, stack):
    value = outputs(tpl).get("NameServers", {}).get("Value")
    assert value is not None, "add an output NameServers for the registrar"
    found = value.get("Fn::Join", [None, None])[1] if isinstance(value, dict) else None
    assert getatt(found) == (zone(stack, DOMAIN), "NameServers"), (
        "join the public zone's NameServers attribute with commas")


# ---- records ----------------------------------------------------------------------------

@pytest.mark.parametrize("type_", ["A", "AAAA"])
def test_the_apex_is_an_alias_to_cloudfront(stack, type_):
    found = record(stack, zone(stack, DOMAIN), DOMAIN, type_)
    alias = found.get("AliasTarget") or {}
    assert alias.get("DNSName") == "d111111abcdef8.cloudfront.net" and alias.get("HostedZoneId") == CLOUDFRONT_ZONE, (
        f"the apex {type_} record is an alias to DistributionDomainName in CloudFront's zone {CLOUDFRONT_ZONE}")
    assert "TTL" not in found and "ResourceRecords" not in found, "an alias record has no TTL and no ResourceRecords"


def test_www_points_at_the_apex(stack):
    found = record(stack, zone(stack, DOMAIN), f"www.{DOMAIN}", "CNAME")
    assert found.get("ResourceRecords") == [DOMAIN] and str(found.get("TTL")) == "300"


def test_the_api_health_check_probes_the_primary_region(stack):
    checks = stack.resources_of("AWS::Route53::HealthCheck")
    assert len(checks) == 1, "add one AWS::Route53::HealthCheck"
    config = stack.value(next(iter(checks.values()))["Properties"]["HealthCheckConfig"])
    assert (config.get("Type"), config.get("FullyQualifiedDomainName"), config.get("ResourcePath")) == (
        "HTTPS", "shop-eu-1234567890.eu-west-1.elb.amazonaws.com", "/health"), (
        "check HTTPS on PrimaryAlbDnsName at /health")
    assert int(config.get("FailureThreshold", 3)) <= 3 and int(config.get("RequestInterval", 30)) in (10, 30)


def test_the_api_fails_over_from_the_primary(stack):
    found = record(stack, zone(stack, DOMAIN), f"api.{DOMAIN}", "A", Failover="PRIMARY")
    checks = list(stack.resources_of("AWS::Route53::HealthCheck"))
    assert found.get("SetIdentifier"), "failover records need a SetIdentifier"
    assert checks and found.get("HealthCheckId") == stack.ref(checks[0]), "the primary uses the health check"
    assert found.get("AliasTarget") == {"DNSName": "shop-eu-1234567890.eu-west-1.elb.amazonaws.com",
                                        "HostedZoneId": "Z32O12XQLNTSW2", "EvaluateTargetHealth": True}


def test_the_api_fails_over_to_the_secondary(stack):
    found = record(stack, zone(stack, DOMAIN), f"api.{DOMAIN}", "A", Failover="SECONDARY")
    assert found.get("SetIdentifier"), "failover records need a SetIdentifier"
    assert found.get("AliasTarget") == {"DNSName": "shop-us-1234567890.us-east-1.elb.amazonaws.com",
                                        "HostedZoneId": "Z35SXDOTRQ7X7K", "EvaluateTargetHealth": True}


def test_the_database_has_an_internal_name(stack):
    found = record(stack, zone(stack, f"internal.{DOMAIN}"), f"db.internal.{DOMAIN}", "CNAME")
    assert found.get("ResourceRecords") == ["shop.c9akciq32.eu-west-1.rds.amazonaws.com"]
    assert int(found.get("TTL", 0)) <= 60, "keep the TTL at 60 seconds or less: a failover changes the endpoint"


# ---- email ------------------------------------------------------------------------------

def identity(stack):
    found = stack.resources_of("AWS::SES::EmailIdentity")
    assert len(found) == 1, "add one AWS::SES::EmailIdentity"
    name = next(iter(found))
    assert stack.value(found[name]["Properties"].get("EmailIdentity")) == DOMAIN, "verify the whole domain"
    return name


def configuration_set(stack):
    found = stack.resources_of("AWS::SES::ConfigurationSet")
    assert len(found) == 1, "add one AWS::SES::ConfigurationSet"
    return next(iter(found))


def test_the_domain_is_an_identity_with_2048_bit_dkim(stack):
    props = stack.value(stack.props(identity(stack)))
    assert props.get("DkimSigningAttributes", {}).get("NextSigningKeyLength") == "RSA_2048_BIT"


@pytest.mark.parametrize("number", [1, 2, 3])
def test_the_dkim_tokens_are_published(stack, number):
    name = identity(stack)
    found = [r for r in records(stack) if r["Name"] == f"{name}.DkimDNSTokenName{number}"]
    assert len(found) == 1, f"publish a CNAME named !GetAtt {name}.DkimDNSTokenName{number}"
    assert found[0].get("Type") == "CNAME" and found[0].get("ResourceRecords") == [f"{name}.DkimDNSTokenValue{number}"], (
        f"its value is !GetAtt {name}.DkimDNSTokenValue{number}")
    assert found[0].get("HostedZoneId") == stack.ref(zone(stack, DOMAIN))


def test_bounces_come_back_to_a_mail_from_subdomain(stack):
    props = stack.value(stack.props(identity(stack))).get("MailFromAttributes", {})
    assert props.get("MailFromDomain") == f"mail.{DOMAIN}"
    found = record(stack, zone(stack, DOMAIN), f"mail.{DOMAIN}", "MX")
    assert found.get("ResourceRecords") == [f"10 feedback-smtp.{REGION}.amazonses.com"]


def test_spf_allows_ses_for_the_mail_from_domain(stack):
    found = record(stack, zone(stack, DOMAIN), f"mail.{DOMAIN}", "TXT")
    assert found.get("ResourceRecords") == ['"v=spf1 include:amazonses.com ~all"'], (
        'the SPF record is the quoted text "v=spf1 include:amazonses.com ~all"')


def test_dmarc_quarantines_and_reports(stack):
    found = record(stack, zone(stack, DOMAIN), f"_dmarc.{DOMAIN}", "TXT")
    text = " ".join(found.get("ResourceRecords", []))
    assert text.startswith('"v=DMARC1;') and text.endswith('"'), "a quoted DMARC record starts with v=DMARC1;"
    assert "p=quarantine" in text or "p=reject" in text, "the policy is quarantine or reject"
    assert f"rua=mailto:dmarc-reports@{DOMAIN}" in text, "send aggregate reports to dmarc-reports@ the domain"


def test_the_configuration_set_suppresses_and_requires_tls(stack):
    props = stack.value(stack.props(configuration_set(stack)))
    assert props.get("Name") == "shop-transactional"
    assert sorted(props.get("SuppressionOptions", {}).get("SuppressedReasons", [])) == ["BOUNCE", "COMPLAINT"]
    assert props.get("DeliveryOptions", {}).get("TlsPolicy") == "REQUIRE"
    assert props.get("ReputationOptions", {}).get("ReputationMetricsEnabled") is True


def test_the_identity_uses_the_configuration_set(stack):
    props = stack.props(identity(stack))
    assert props.get("ConfigurationSetAttributes", {}).get("ConfigurationSetName") == {"Ref": configuration_set(stack)}


def test_bounces_and_complaints_go_to_a_topic(stack):
    found = stack.resources_of("AWS::SES::ConfigurationSetEventDestination")
    assert len(found) == 1, "add one AWS::SES::ConfigurationSetEventDestination"
    props = next(iter(found.values()))["Properties"]
    assert props.get("ConfigurationSetName") == {"Ref": configuration_set(stack)}
    destination = props.get("EventDestination", {})
    types = {t.lower() for t in destination.get("MatchingEventTypes", [])}
    assert {"bounce", "complaint"} <= types and destination.get("Enabled") is True
    topics = list(stack.resources_of("AWS::SNS::Topic"))
    assert topics and destination.get("SnsDestination", {}).get("TopicARN") == {"Ref": topics[0]}


# ---- who may send -----------------------------------------------------------------------

def sender_policy(stack):
    found = stack.resources_of("AWS::IAM::ManagedPolicy")
    assert len(found) == 1, "add one AWS::IAM::ManagedPolicy for the senders"
    return stack.value(next(iter(found.values()))["Properties"]["PolicyDocument"])


def send(stack, from_address, resource=IDENTITY, action="ses:SendEmail"):
    request = iam.Request(SENDER, action, resource, context={"ses:FromAddress": from_address})
    return iam.evaluate(request, identity=[sender_policy(stack)])


def test_the_sender_policy_is_valid(stack):
    assert iam.validate(sender_policy(stack)) == []


def test_senders_send_as_no_reply(stack):
    assert send(stack, f"no-reply@{DOMAIN}") == iam.ALLOW
    assert send(stack, f"no-reply@{DOMAIN}", f"arn:aws:ses:{REGION}:{ACCOUNT}:configuration-set/shop-transactional") == iam.ALLOW


@pytest.mark.parametrize("from_address", [f"ceo@{DOMAIN}", "no-reply@other.example.com"])
def test_senders_cannot_send_as_anybody_else(stack, from_address):
    assert send(stack, from_address) != iam.ALLOW, f"sending as {from_address} must be denied"


@pytest.mark.parametrize("resource,action", [
    (f"arn:aws:ses:{REGION}:{ACCOUNT}:identity/other.example.com", "ses:SendEmail"),
    (IDENTITY, "ses:DeleteEmailIdentity"),
    (IDENTITY, "ses:PutEmailIdentityDkimAttributes"),
])
def test_senders_can_do_nothing_else(stack, resource, action):
    assert send(stack, f"no-reply@{DOMAIN}", resource, action) != iam.ALLOW, f"{action} on {resource} must be denied"
