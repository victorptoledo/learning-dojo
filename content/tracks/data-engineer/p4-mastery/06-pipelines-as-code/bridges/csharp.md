---
from: csharp
status: draft
concept: "CI/CD for data"
from_way: "SQL Server Data Tools projects and DACPAC deployments."
native_way: "dbt or SQL projects in Git with CI builds, contracts and Terraform-managed warehouses."
sensei_tip: "A DACPAC compares the desired schema with the target and generates a plan; terraform plan and dbt state comparison apply the same idea to infrastructure and models."
---

| .NET / SQL Server | Data platform |
| --- | --- |
| SSDT project | dbt project |
| DACPAC publish | CI-tested deployment |
| schema compare | manifest comparison and data diff |
| Azure DevOps release | pipeline with approvals |
