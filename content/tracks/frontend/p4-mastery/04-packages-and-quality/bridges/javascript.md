---
from: javascript
status: draft
concept: "Packages and code quality"
from_way: "npm install of whatever the tutorial says, and code style by habit."
native_way: "Deliberate ranges, a committed lockfile, npm ci in CI, and linters and formatters on every commit."
sensei_tip: "Read npm outdated's three columns: wanted is what your ranges allow, latest may be a breaking major that needs an edit and a changelog read."
---

| Habit | Better |
| --- | --- |
| `"*"`, `"latest"` | `^x.y.z` |
| lockfile in `.gitignore` | commit it |
| `npm install` in CI | `npm ci` |
| style debates in review | Prettier on save |
