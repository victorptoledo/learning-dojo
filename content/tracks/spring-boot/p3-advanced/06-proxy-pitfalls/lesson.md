# Proxy Pitfalls

The AOP lesson showed that `@Transactional`, `@Cacheable`, `@Async` and your own aspects all
work the same way: a proxy that wraps the bean and runs advice around the call. This kata makes
you write two aspects, an audit and a retry, get their order right around the transaction
advice, and fix the classic self-invocation bug. Press **Enter** to create the kata folder and
open it.
