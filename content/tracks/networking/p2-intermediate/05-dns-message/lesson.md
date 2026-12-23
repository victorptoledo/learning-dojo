# DNS Message

You have read what a resolver asks and what the servers answer. Now write the bytes: this kata
is the core of `dig`, a query builder and a response decoder for the format of RFC 1035. It is
also a first contact with parsing hostile input, because a DNS name can point to itself and hang
a careless parser. The checkpoint of this phase builds a resolver on the same ideas. Press
**Enter** to create the kata folder and open it.
