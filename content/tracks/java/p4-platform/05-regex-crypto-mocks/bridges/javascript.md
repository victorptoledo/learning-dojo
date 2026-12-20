---
from: javascript
status: draft
concept: "Regex, crypto and mocks"
from_way: "Regex literals, node:crypto (createHash, createHmac, timingSafeEqual), and jest.fn or vi.fn mocks."
native_way: "Pattern objects, the JCA, and Mockito."
sensei_tip: "crypto.timingSafeEqual is MessageDigest.isEqual; a jest mock records calls the same way a Mockito mock does, but Java needs the type to mock, which Mockito builds at run time."
---

| JavaScript | Java |
| --- | --- |
| `/(?<y>\d{4})/` | `Pattern.compile("(?<y>\\d{4})")` |
| `str.matchAll(re)` | `matcher.results()` |
| `createHmac('sha256', key)` | `Mac.getInstance("HmacSHA256")` |
| `timingSafeEqual` | `MessageDigest.isEqual` |
| `vi.fn().mockReturnValue(x)` | `when(mock.m()).thenReturn(x)` |
| `expect(fn).toHaveBeenCalledWith` | `verify(mock).m(...)` |
