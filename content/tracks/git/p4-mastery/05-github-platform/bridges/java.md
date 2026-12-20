---
from: java
status: draft
concept: "Working on GitHub"
from_way: "A Jenkins job configured in a web UI, Jira for issues and Nexus for artifacts."
native_way: "Everything next to the code on GitHub: Actions workflows in the repository, issues and Projects, Packages for Maven artifacts, Pages for the docs."
sensei_tip: "actions/setup-java with cache: maven restores ~/.m2 between runs; publishing to GitHub Packages only needs a server entry using GITHUB_TOKEN and permissions: packages: write."
---

| Java world | GitHub |
| --- | --- |
| Jenkinsfile | `.github/workflows/*.yml` |
| Maven profiles per JDK | `strategy.matrix.java` |
| Nexus or Artifactory | GitHub Packages, `ghcr.io` |
| Javadoc on a web server | GitHub Pages |
| Jira tickets | issues and Projects |
