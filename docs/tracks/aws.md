# AWS Cloud Architecture

Amazon Web Services without an AWS bill: the shared responsibility model, IAM and least privilege, EC2, S3, VPC networking, CloudFormation and CDK, RDS and DynamoDB, Lambda and serverless, ECS and EKS, CloudWatch, multi-account guardrails, security services, high availability, cost and the Well-Architected Framework. Every kata is checked offline, with no account and no credentials.

- **Id:** `aws` · **Archetype:** `platform` ([D003](../adr/D003-four-track-archetypes.md)) · **Status:** `draft` ([D086](../adr/D086-reviewed-means-human-reviewed.md))
- **Size:** 5 phases, 29 nodes (17 lessons, 8 katas, 4 checkpoints), 7,350 XP; 0 nodes marked `reviewed`
- **Runner images:** `dojo-aws` ([catalogue](../runner-images.md))
- **Content:** [`content/tracks/aws/`](../../content/tracks/aws/)

## Phases

| Phase | Goal | Lessons | Katas | Checkpoint |
|---|---|---|---|---|
| P0 First Steps | What the cloud is, the shared responsibility model, regions and accounts, and a first CloudFormation template | 1 | 1 | none |
| P1 Fundamentals | IAM and least privilege, EC2, S3, VPC networking and infrastructure as code with CloudFormation and CDK | 5 | 1 | 300 XP |
| P2 Intermediate | RDS and DynamoDB, Lambda and serverless messaging, ECS and EKS, and CloudWatch observability | 4 | 2 | 400 XP |
| P3 Advanced | Multi-account IAM and guardrails, security services, high availability and disaster recovery, and cost | 4 | 2 | 450 XP |
| P4 Mastery | The Well-Architected Framework, observable stacks, running AWS in production, and DNS and email with Route 53 and SES | 3 | 2 | 500 XP |

## Belts

| Belt | XP | Title |
|---|---|---|
| White Belt | 0 | Console Clicker |
| Yellow Belt | 300 | S3 & EC2 Deployer |
| Green Belt | 800 | IAM Security Guardian |
| Purple Belt | 1500 | VPC & Networking Builder |
| Brown Belt | 2500 | Serverless & EventBridge Pro |
| Black Belt | 5000 | AWS Solutions Architect |
| Sensei | 6500 | Cloud Mastermind |

## Sidequests

4: at least one per phase from P1, plus extras for central blocks ([D089](../adr/D089-sidequests-follow-the-track-content.md)). Each unlocks when its requirements are met ([D030](../adr/D030-sidequests-unlock-by-requirements.md)). The one marked *portfolio* can be published on your own GitHub when finished ([D093](../adr/D093-portfolio-sidequests.md), [guide](../portfolio-guide.md)).

| Level | Title | Stages | Requires | Images |
|---|---|---|---|---|
| N1 | Private static site | 3 | `aws:P1` | dojo-aws |
| N2 | Three-tier network | 4 | `aws:P2` | dojo-aws |
| N3 | Event sign-ups (portfolio) | 4 | `aws:P3` | dojo-aws |
| N4 | Production web app | 5 | `aws:P4` | dojo-aws |

## Design decisions

Choices made for this track. The maintainer keeps the full text, in Portuguese, in their own notes ([D087](../adr/D087-documentation-lives-in-the-repository.md)).

- **D043** AWS sidequests: four themes and the `dojo_aws.stack` template resolver.
- **D067** Checkpoints 3 and 4 without new phases: resilient backups and a Well-Architected review.
- **D078** In the `dojo-aws` IAM evaluator, a resource policy that names only the account delegates to the identity policy; a KMS key policy must always allow.

---

Generated from the manifests in `content/` by `python docs/tracks/generate.py .` Run it again when the track changes.
