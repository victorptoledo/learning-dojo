# Pipelines as Code: CI/CD and Infrastructure as Code for Data

Data pipelines are software, and the practices that make software safe to change apply to them:
version control, review, automated tests, repeatable deployments and infrastructure described
as code. The data twist is that a pipeline change also changes **data that already exists** and
that other teams depend on. This lesson covers DataOps: environments, CI for data, deployment
strategies and infrastructure as code for the platform.

## Everything in Git

- **Transformations** (dbt models, SQL, Spark jobs), **orchestration** (Airflow DAGs, Dagster
  assets), **contracts and tests**, **infrastructure** (warehouses, buckets, IAM, connectors) and
  **configuration** all live in repositories and change through pull requests.
- No manual changes in production consoles: what is not in Git will be lost or will drift.
- Secrets live in a secrets manager, referenced by name.

## Environments

| Environment | Data | Purpose |
| --- | --- | --- |
| **dev** (per developer or per branch) | a sample, or zero-copy clones of production | building and trying changes |
| **CI** | a temporary schema per pull request, built from production state | automated checks on every change |
| **staging / pre-prod** | production-like volumes | integration and performance checks |
| **prod** | the real thing | only through the deployment pipeline |

Warehouses make this affordable: Snowflake zero-copy clones, BigQuery table snapshots and
Databricks shallow clones give realistic data without copying it.

## CI for data

A good pull request pipeline for a dbt-style project:

1. **Lint and compile**: SQL style (SQLFluff), the project compiles, references resolve.
2. **Slim CI**: compare the PR's manifest with production's and build only **modified models
   and everything downstream** (`dbt build --select state:modified+ --defer --state prod/`);
   unchanged upstream models are read from production (*defer*) instead of rebuilt.
3. **Tests**: unit tests on transformation logic with fixed inputs, data tests (not null, unique,
   relationships, accepted values) on the built models, and contract checks.
4. **Breaking-change detection**: a column removed, renamed or retyped in a model with
   consumers is a breaking change. Model **contracts** and **versions** make it explicit; data
   diff tools compare the PR's output with production row by row.
5. **Cost and run time**: fail or warn when a change makes a model much more expensive.

The result is posted on the pull request so reviewers see what the change does to the data, not
only to the code.

## CD: deploying data changes

- **Deploy the code, then let the orchestrator run it**, or run the build as part of the deploy
  for small projects. Either way, deploy from the main branch with the same artifact CI tested.
- **Blue/green for data**: build the new version of the tables into a separate schema, test it,
  then **swap** (views or schema aliases point to the new version). Rollback is swapping back.
- **Write-audit-publish (WAP)**: write to a staging branch or table (Iceberg and Nessie branches,
  Delta clones), audit with tests, publish atomically. Consumers never see half-loaded data.
- **Backfills** after logic changes are planned deployments too: bounded, idempotent, and
  monitored.
- **Breaking changes** go through deprecation: publish the new version next to the old one,
  migrate consumers, then remove the old version on an announced date.

## Infrastructure as code for the platform

Terraform (or OpenTofu, Pulumi, CloudFormation) describes the platform:

```hcl
resource "snowflake_warehouse" "transform" {
  name           = "TRANSFORM_WH"
  warehouse_size = "SMALL"
  auto_suspend   = 60
}

resource "aws_s3_bucket" "lake" {
  bucket = "acme-lake-prod"
}

resource "aws_s3_bucket_lifecycle_configuration" "lake" {
  bucket = aws_s3_bucket.lake.id
  rule {
    id     = "raw-to-ia"
    status = "Enabled"
    filter { prefix = "raw/" }
    transition {
      days          = 30
      storage_class = "STANDARD_IA"
    }
  }
}
```

- Warehouses, databases, schemas, roles and grants; buckets and lifecycle rules; streaming topics
  and their retention; connectors (Fivetran and Airbyte have providers); orchestrator deployments.
- Plans are reviewed in pull requests (`terraform plan` posted as a comment) and applied by the
  pipeline, with state stored remotely and locked.
- Access is code too: roles and grants in Terraform make permission reviews possible and drift
  visible.

## Summary

- Put transformations, orchestration, tests, contracts and infrastructure in Git; no console
  changes.
- Give every change a CI run on realistic data: slim builds of modified models and their
  descendants, tests, contracts and breaking-change checks.
- Deploy with blue/green swaps or write-audit-publish so consumers never see broken data, and
  deprecate breaking changes.
- Describe the platform with infrastructure as code, reviewed through plans.

## Further reading

- dbt, "Continuous integration in dbt": <https://docs.getdbt.com/docs/deploy/continuous-integration>
- dbt, "Node selection: state": <https://docs.getdbt.com/reference/node-selection/methods#state>
- dbt, "Model contracts": <https://docs.getdbt.com/docs/mesh/govern/model-contracts>
- Snowflake, "Cloning considerations": <https://docs.snowflake.com/en/user-guide/object-clone>
- Apache Iceberg, "Branching and tagging": <https://iceberg.apache.org/docs/latest/branching/>
- Terraform Snowflake provider: <https://registry.terraform.io/providers/Snowflake-Labs/snowflake/latest/docs>
