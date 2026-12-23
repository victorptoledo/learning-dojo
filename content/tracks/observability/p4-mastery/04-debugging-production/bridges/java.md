---
from: java
status: draft
concept: "Debug with evidence"
from_way: "You set a breakpoint and step until the state looks wrong."
native_way: "You compare a thousand bad requests with a thousand good ones and ask what differs."
sensei_tip: "A debugger shows one request in full. A comparison shows what the failures share, and that is usually the cause."
---

| Java world | Debugging production |
| --- | --- |
| conditional breakpoint | filter by attribute |
| diff of two heap dumps | diff of two groups |
| git bisect | timeline of releases |
| unit test that fails | prediction that can fail |
