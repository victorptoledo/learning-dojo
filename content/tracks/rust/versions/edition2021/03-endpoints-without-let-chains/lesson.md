# Endpoints Without Let Chains

A configuration loader checks `host:port` lines in several steps, each of which can fail. The
crate is on the **2021 edition**, so the steps cannot be chained in one `if` with `&& let`.
Write them with `let ... else`, nested `if let` or `Option` methods. Press **Enter** to create the
kata folder and open it.
