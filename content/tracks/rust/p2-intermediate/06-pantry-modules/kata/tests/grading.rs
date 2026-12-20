use kata::pantry::{Item, Pantry};
use kata::units::{UnitError, parse_grams};
use std::fs;
use std::path::{Path, PathBuf};

fn src() -> PathBuf {
    Path::new(env!("CARGO_MANIFEST_DIR")).join("src")
}

fn read(path: &Path) -> String {
    fs::read_to_string(path).unwrap_or_else(|_| panic!("{} should exist", path.display()))
}

/// Every .rs file under src/, with its text.
fn sources() -> Vec<(PathBuf, String)> {
    let mut found = Vec::new();
    let mut folders = vec![src()];
    while let Some(folder) = folders.pop() {
        for entry in fs::read_dir(&folder).unwrap().flatten() {
            let path = entry.path();
            if path.is_dir() {
                folders.push(path);
            } else if path.extension().is_some_and(|ext| ext == "rs") {
                let text = read(&path);
                found.push((path, text));
            }
        }
    }
    found
}

#[test]
fn the_short_paths_are_re_exported() {
    assert_eq!(kata::parse_grams("500g"), Ok(500));
    assert_eq!(kata::parse_grams("x"), Err(kata::UnitError::UnknownUnit));
    let item: kata::Item = kata::Item::parse("rice; 500g; 120").unwrap();
    let mut pantry = kata::Pantry::new();
    pantry.add(item);
    assert_eq!(pantry.total_grams(), 500);
}

#[test]
fn lib_rs_only_declares_and_re_exports() {
    let lib = read(&src().join("lib.rs"));
    for definition in ["fn ", "struct ", "enum ", "impl "] {
        assert!(
            !lib.contains(definition),
            "src/lib.rs should only hold `mod` and `pub use` lines, but it has `{}`",
            definition.trim()
        );
    }
}

#[test]
fn units_and_pantry_have_their_own_files() {
    assert!(src().join("units.rs").exists(), "src/units.rs should exist");
    assert!(
        src().join("pantry.rs").exists() || src().join("pantry").join("mod.rs").exists(),
        "src/pantry.rs or src/pantry/mod.rs should exist"
    );
}

#[test]
fn split_fields_is_no_longer_public() {
    for (path, text) in sources() {
        assert!(
            !text.contains("pub fn split_fields"),
            "{} still makes split_fields public: make it private or pub(crate)",
            path.display()
        );
    }
    assert!(
        sources()
            .iter()
            .any(|(_, text)| text.contains("fn split_fields")),
        "keep the split_fields helper, just not in the public API"
    );
}

#[test]
fn units_rs_has_its_own_unit_tests() {
    let units = read(&src().join("units.rs"));
    assert!(
        units.contains("#[cfg(test)]"),
        "src/units.rs needs a #[cfg(test)] module"
    );
    assert!(
        units.matches("#[test]").count() >= 2,
        "write at least two #[test] functions in src/units.rs"
    );
}

#[test]
fn parse_grams_has_a_doc_example() {
    let units = read(&src().join("units.rs"));
    let before = units
        .split("pub fn parse_grams")
        .next()
        .expect("src/units.rs defines pub fn parse_grams");
    let doc: Vec<&str> = before
        .lines()
        .rev()
        .take_while(|line| line.trim_start().starts_with("///") || line.trim().starts_with("#["))
        .collect();
    assert!(
        doc.iter().any(|line| line.contains("```")),
        "give parse_grams a /// doc comment with an example in a ``` block"
    );
}

#[test]
fn grams_still_work() {
    assert_eq!(parse_grams("500g"), Ok(500));
    assert_eq!(parse_grams(" 250 g "), Ok(250));
    assert_eq!(parse_grams("0g"), Ok(0));
}

#[test]
fn kilograms_with_up_to_three_decimals() {
    assert_eq!(parse_grams("2kg"), Ok(2000));
    assert_eq!(parse_grams("1.5kg"), Ok(1500));
    assert_eq!(parse_grams("0.125kg"), Ok(125));
    assert_eq!(parse_grams("0.1kg"), Ok(100));
    assert_eq!(parse_grams(" 1.5 kg "), Ok(1500));
    assert_eq!(parse_grams("10.05kg"), Ok(10050));
}

#[test]
fn empty_and_unknown_units_are_errors() {
    assert_eq!(parse_grams(""), Err(UnitError::Empty));
    assert_eq!(parse_grams("   "), Err(UnitError::Empty));
    assert_eq!(parse_grams("5lb"), Err(UnitError::UnknownUnit));
    assert_eq!(parse_grams("5"), Err(UnitError::UnknownUnit));
}

#[test]
fn bad_numbers_are_errors() {
    for input in [
        "-1g", "abc g", "1.5g", "1.2345kg", "1.kg", ".5kg", "kg", "g", "1,5kg",
    ] {
        assert_eq!(parse_grams(input), Err(UnitError::BadNumber), "{input:?}");
    }
}

#[test]
fn huge_weights_do_not_overflow() {
    assert_eq!(parse_grams("5000000kg"), Err(UnitError::BadNumber));
    assert_eq!(parse_grams("4294967296g"), Err(UnitError::BadNumber));
}

#[test]
fn items_read_kilograms_too() {
    let item = Item::parse("flour; 1.5kg; 200").unwrap();
    assert_eq!(item.grams, 1500);
    assert_eq!(Item::parse("flour; 1.5lb; 200"), None);
    assert_eq!(Item::parse("; 1kg; 200"), None);
}

#[test]
fn the_pantry_still_sorts_what_expires() {
    let mut pantry = Pantry::new();
    for line in [
        "milk; 1kg; 12",
        "rice; 2kg; 120",
        "eggs; 0.6kg; 9",
        "jam; 250g; 12",
    ] {
        pantry.add(Item::parse(line).unwrap());
    }
    assert_eq!(pantry.total_grams(), 3850);
    let soon: Vec<&str> = pantry
        .expiring_by(12)
        .iter()
        .map(|item| item.name.as_str())
        .collect();
    assert_eq!(soon, ["eggs", "milk", "jam"]);
}
