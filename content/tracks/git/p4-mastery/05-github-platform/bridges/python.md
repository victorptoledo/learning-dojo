---
from: python
status: draft
concept: "Working on GitHub"
from_way: "Running pytest locally and uploading to PyPI by hand with twine."
native_way: "Workflows that test every pull request across Python versions and publish to PyPI from a tag with trusted publishing."
sensei_tip: "PyPI's trusted publishing uses GitHub's OIDC token (permissions: id-token: write) with pypa/gh-action-pypi-publish, so no API token is stored as a secret."
---

| Python habit | GitHub |
| --- | --- |
| tox environments | `strategy.matrix.python-version` |
| `twine upload` by hand | trusted publishing from a release workflow |
| Read the Docs | GitHub Pages (or keep RTD) |
| CONTRIBUTING.rst | fork, branch, pull request with `gh` |
| pip-audit runs | Dependabot alerts and updates |
