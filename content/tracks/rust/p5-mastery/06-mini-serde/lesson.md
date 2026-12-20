# Mini Serde

The ecosystem lesson showed serde's data model: types describe themselves in a few shapes,
formats write those shapes, and derive writes the glue. The runner has no internet, so instead
of pulling serde you build a small serde: `Serialize` impls for the standard types, a JSON
format with correct string escaping, and a `macro_rules!` macro that generates what
`#[derive(Serialize)]` would. A property test, proptest style, checks your escaping on hundreds
of generated strings. Press **Enter** to create the kata folder and open it.
