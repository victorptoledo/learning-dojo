---
from: python
status: draft
concept: "CI/CD for data"
from_way: "Running notebooks and scripts by hand against production."
native_way: "Code in Git, tests in CI on cloned data, deployments by the pipeline and infrastructure in Terraform."
sensei_tip: "dbt's manifest.json is plain JSON: a few lines of Python comparing two manifests give you modified models, their descendants and removed columns, which is what the next kata asks for."
---

| Python habit | DataOps practice |
| --- | --- |
| notebooks run by hand | jobs deployed by the pipeline |
| pytest | unit tests for transformations |
| great_expectations, dbt tests | data tests in CI |
| `.env` files | a secrets manager |
