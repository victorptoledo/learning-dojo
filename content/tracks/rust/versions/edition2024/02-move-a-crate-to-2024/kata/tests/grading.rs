use kata::{c_abs, dojo_double, Lengths};

#[test]
fn lookup_computes_new_words_and_reuses_cached_ones() {
    let lengths = Lengths::new();
    assert_eq!(lengths.lookup("ferris"), 6);
    assert_eq!(lengths.lookup("crab"), 4);
    assert_eq!(lengths.lookup("ferris"), 6);
    assert_eq!(lengths.lookup("ñandú"), 5);
    assert_eq!(lengths.cached(), 3);
}

#[test]
fn the_c_functions_keep_their_behaviour() {
    assert_eq!(c_abs(-7), 7);
    assert_eq!(c_abs(12), 12);
    assert_eq!(dojo_double(21), 42);
    assert_eq!(dojo_double(-4), -8);
}

#[test]
fn structure_the_crate_is_on_the_2024_edition() {
    let manifest = std::fs::read_to_string(concat!(env!("CARGO_MANIFEST_DIR"), "/Cargo.toml"))
        .expect("Cargo.toml is readable");
    let edition = manifest
        .lines()
        .map(|line| line.replace(' ', ""))
        .find(|line| line.starts_with("edition="));
    assert_eq!(edition.as_deref(), Some("edition=\"2024\""), "set edition = \"2024\" in Cargo.toml");
}
