---
from: csharp
status: draft
concept: "Working on GitHub"
from_way: "Azure DevOps pipelines, boards and artifact feeds."
native_way: "GitHub Actions, issues and Projects, and GitHub Packages for NuGet, close to Azure DevOps concepts."
sensei_tip: "Azure Pipelines stages and jobs map to Actions jobs with needs; environments with approvals exist in both, and the Azure login action supports OIDC federation."
---

| Azure DevOps | GitHub |
| --- | --- |
| `azure-pipelines.yml` | `.github/workflows/*.yml` |
| Boards work items | issues and Projects |
| Artifacts feeds | GitHub Packages (NuGet) |
| environments and approvals | environments with required reviewers |
| service connections | OIDC with `id-token: write` |
