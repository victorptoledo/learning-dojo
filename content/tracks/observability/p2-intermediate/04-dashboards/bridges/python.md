---
from: python
status: draft
concept: "Dashboards that answer a question"
from_way: "A notebook with a matplotlib chart for each column of the data."
native_way: "A few panels in a fixed order, with units, thresholds and an objective line."
sensei_tip: "A notebook explores and a dashboard monitors. Explore first, then promote only the plots that changed your mind."
---

| Python world | Dashboards |
| --- | --- |
| plt.ylabel('s') | unit |
| plt.axhline(0.3) | threshold line |
| sns.heatmap | heatmap of a histogram |
| a notebook in Git | dashboard JSON in Git |
