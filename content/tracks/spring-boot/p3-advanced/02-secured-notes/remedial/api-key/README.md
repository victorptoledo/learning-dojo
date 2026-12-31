# The API Key

Practice for *Secured Notes*. Machines do not type passwords. They send a key in a header: `X-Api-Key: …`. Write the filter that turns the key into a user of Spring Security. `KeyStore` is done: `find(key)`
returns the `Client` (a name and its roles) for a key, if there is one. `DoorController` is done too.

**`ApiKeyFilter`** extends `OncePerRequestFilter`:

- without the header: do nothing and go on in the chain. The rules decide later if that is enough;
- with a known key: put an authenticated `UsernamePasswordAuthenticationToken` in a **new** `SecurityContext`. The principal is the name of the client, the credentials are `null` (do not keep the key), and each role
  becomes the authority `ROLE_…`. Then go on;
- with an unknown key: answer `401` and stop. Do not go on as an anonymous user: somebody with a wrong key wants to know.

**`SecurityConfig`**: a `SecurityFilterChain` for a stateless API.

| Request | Who |
| --- | --- |
| `GET /status` | everybody |
| `POST /doors/**` | role `OPERATOR` (`403` for the other clients) |
| everything else | any client |

No sessions, CSRF off, your filter **before** `AuthorizationFilter`, and `401` when there is no key: `exceptionHandling(e -> e.authenticationEntryPoint(new HttpStatusEntryPoint(HttpStatus.UNAUTHORIZED)))`.

Create the filter with `new` inside the configuration. Spring Boot adds every filter that is a **bean** to all requests a second time, outside the security chain.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
