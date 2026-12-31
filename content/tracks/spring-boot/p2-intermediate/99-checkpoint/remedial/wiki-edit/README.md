# Two People, One Page

Practice for *Checkpoint 2*. Ada and Linus open the same wiki page. Ada saves. Then Linus saves, and Ada's text is gone: a **lost update**. With **optimistic locking** the second save is refused.

`WikiPage` has a slug, a text and a version. `PageView` and `PageEdit` (`text`, `version`) are done.

1. **`WikiPage`**: mark the field `version` with `@Version`. JPA then adds one to it on every update, and an update with an old version fails.
2. **`WikiService.edit(slug, edit)`**, in a transaction: load the page (`NoSuchElementException` when it is not there), compare `edit.version()` with the page's, throw
   `ObjectOptimisticLockingFailureException(WikiPage.class, slug)` when they are different, otherwise change the text and return the new `PageView`. The new version only exists after the update was
   sent, so use `saveAndFlush`.
3. **`WikiController`**: `PUT /pages/{slug}` with a `PageEdit` answers `200` with the new `PageView`; `404` for an unknown page; `409` with a `ProblemDetail` whose
   `detail` is `somebody else changed this page` for an old version.

Why both checks? Yours compares with the version that Linus **saw** ten minutes ago. `@Version` protects the last milliseconds, when two requests load the same row at the same time. Both throw the same
exception, so one `@ExceptionHandler` is enough.

Save a file to run the checks. Passing gives practice XP; it does not change the checkpoint.
