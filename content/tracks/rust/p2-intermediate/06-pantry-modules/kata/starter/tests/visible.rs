// These pass with the starter. The grading tests also use the module paths of README.md.
use kata::{Item, Pantry, parse_grams};

#[test]
fn grams_are_read() {
    assert_eq!(parse_grams(" 500g "), Ok(500));
}

#[test]
fn a_pantry_lists_what_expires_soonest_first() {
    let mut pantry = Pantry::new();
    pantry.add(Item::parse("milk; 1000g; 12").unwrap());
    pantry.add(Item::parse("rice; 500g; 120").unwrap());
    pantry.add(Item::parse("eggs; 600g; 9").unwrap());
    let names: Vec<&str> = pantry
        .expiring_by(30)
        .iter()
        .map(|item| item.name.as_str())
        .collect();
    assert_eq!(names, ["eggs", "milk"]);
    assert_eq!(pantry.total_grams(), 2100);
}
