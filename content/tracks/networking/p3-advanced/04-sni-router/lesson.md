# SNI Router

In the TLS lesson you saw that the first message of a handshake travels in the clear and names
the site the client wants. Load balancers in passthrough mode, Kubernetes gateways and corporate
firewalls all read it. In this kata you do the same: parse the ClientHello byte by byte, even
when it arrives in pieces, and choose the backend. The tests include real ClientHellos made by
OpenSSL. Press **Enter** to create the kata folder and open it.
