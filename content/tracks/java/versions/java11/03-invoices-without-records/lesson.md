# Invoices Without Records

A billing service still runs on Java 11. Write its `Money` value class and the code that labels,
adds up and prints invoices, the Java 11 way: a final class instead of a record, a `switch`
statement instead of a switch expression, and a `StringBuilder` instead of a text block. The kata
is compiled with `--release 11`, so the newer syntax does not compile. Press **Enter** to create
the kata folder and open it.
