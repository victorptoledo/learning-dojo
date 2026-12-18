# Account Store

The lesson covered databases from Node.js, authentication with passwords, sessions and tokens,
and the debugger. This kata builds the core of a login system on the built-in `node:sqlite` and
`node:crypto`: scrypt password hashes compared in constant time, random session tokens stored
only as hashes, expiry with an injected clock, parameterised SQL, and a password change that
ends every session in one transaction. Press **Enter** to create the kata folder and open it.
