use kata::{impl_serialize, to_json};

struct Point {
    x: i64,
    y: i64,
}
impl_serialize!(Point { x, y });

#[test]
fn a_list_of_numbers() {
    assert_eq!(to_json(&vec![1, 2, 3]).unwrap(), "[1,2,3]");
}

#[test]
fn a_struct() {
    assert_eq!(to_json(&Point { x: 1, y: 2 }).unwrap(), "{\"x\":1,\"y\":2}");
}
