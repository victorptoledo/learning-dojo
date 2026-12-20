use kata::temperature::{to_celsius, to_fahrenheit};
use std::fs;
use std::path::Path;

fn source(name: &str) -> String {
    let path = Path::new(env!("CARGO_MANIFEST_DIR")).join("src").join(name);
    fs::read_to_string(&path).unwrap_or_else(|_| panic!("{} should exist", path.display()))
}

#[test]
fn the_module_path_and_the_short_paths_both_work() {
    assert_eq!(to_fahrenheit(0.0), 32.0);
    assert_eq!(kata::to_fahrenheit(37.0), 98.6);
    assert_eq!(kata::to_celsius(98.6), 37.0);
    assert_eq!(to_celsius(-40.0), -40.0);
}

#[test]
fn lib_rs_only_declares_and_re_exports() {
    let lib = source("lib.rs");
    assert!(!lib.contains("fn "), "move the functions out of src/lib.rs");
}

#[test]
fn round_tenth_is_a_private_helper() {
    let module = source("temperature.rs");
    assert!(
        module.contains("fn round_tenth"),
        "keep round_tenth in src/temperature.rs"
    );
    assert!(
        !module.contains("pub fn round_tenth"),
        "round_tenth should not be public"
    );
}

#[test]
fn the_module_tests_itself() {
    let module = source("temperature.rs");
    assert!(module.contains("#[cfg(test)]"), "add a #[cfg(test)] module");
    assert!(module.contains("#[test]"), "add at least one #[test]");
}
