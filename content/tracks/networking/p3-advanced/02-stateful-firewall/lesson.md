# Stateful Firewall

The last lesson said that a stateful firewall only needs rules for who may *start* a
conversation, because it remembers the rest. In this kata you write that memory: a connection
tracker that follows TCP from SYN to FIN, gives UDP and ICMP short timers, lets related ICMP
errors through and survives a full table. When you finish, "the connection drops after some
minutes idle" will never be a mystery again. Press **Enter** to create the kata folder and open
it.
