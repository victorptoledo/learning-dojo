# Slim CI

The DataOps lesson described a pull request pipeline that builds only what a change can affect,
reads everything else from production, and stops changes that break a model's contract. You
write that decision logic over two manifests: modified models, their descendants in dependency
order, the parents to defer, and the contract violations that should block the merge. Press
**Enter** to create the kata folder and open it.
