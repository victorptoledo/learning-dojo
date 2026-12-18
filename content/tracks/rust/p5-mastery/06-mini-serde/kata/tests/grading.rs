use kata::{impl_serialize, to_json, JsonError, Serialize, SerializeSeq, SerializeStruct, Serializer};

// ---- Types described with the macro ----------------------------------------------------

struct Point {
    x: i64,
    y: i32,
}
impl_serialize!(Point { x, y });

struct Renamed {
    order_id: u64,
    unit_price: f64,
}
impl_serialize!(Renamed { order_id as "orderId", unit_price as "unitPrice" });

#[allow(dead_code)]
enum Kind {
    Delivery,
    Pickup,
}
impl_serialize!(enum Kind { Delivery, Pickup });

struct Order {
    id: u32,
    kind: Kind,
    coupon: Option<String>,
    path: Vec<Point>,
    paid: bool,
}
impl_serialize!(Order { id, kind, coupon, path, paid, });

struct Empty {}
impl_serialize!(Empty {});

// ---- A second format, to see the data model itself --------------------------------------

struct Shape;
struct ShapeSeq(String);
struct ShapeStruct(String, bool);

impl Serializer for Shape {
    type Ok = String;
    type Error = ();
    type SerializeSeq = ShapeSeq;
    type SerializeStruct = ShapeStruct;
    fn serialize_bool(self, v: bool) -> Result<String, ()> { Ok(format!("bool({v})")) }
    fn serialize_i64(self, v: i64) -> Result<String, ()> { Ok(format!("i64({v})")) }
    fn serialize_u64(self, v: u64) -> Result<String, ()> { Ok(format!("u64({v})")) }
    fn serialize_f64(self, v: f64) -> Result<String, ()> { Ok(format!("f64({v})")) }
    fn serialize_str(self, v: &str) -> Result<String, ()> { Ok(format!("str({v})")) }
    fn serialize_none(self) -> Result<String, ()> { Ok("none".into()) }
    fn serialize_some<T: Serialize + ?Sized>(self, value: &T) -> Result<String, ()> {
        Ok(format!("some({})", value.serialize(Shape)?))
    }
    fn serialize_unit_variant(self, name: &'static str, variant: &'static str) -> Result<String, ()> {
        Ok(format!("variant({name}::{variant})"))
    }
    fn serialize_seq(self, len: Option<usize>) -> Result<ShapeSeq, ()> {
        Ok(ShapeSeq(format!("seq{len:?}[")))
    }
    fn serialize_struct(self, name: &'static str, len: usize) -> Result<ShapeStruct, ()> {
        Ok(ShapeStruct(format!("struct {name}/{len}{{"), true))
    }
}

impl SerializeSeq for ShapeSeq {
    type Ok = String;
    type Error = ();
    fn serialize_element<T: Serialize + ?Sized>(&mut self, value: &T) -> Result<(), ()> {
        self.0.push_str(&value.serialize(Shape)?);
        self.0.push(';');
        Ok(())
    }
    fn end(mut self) -> Result<String, ()> {
        self.0.push(']');
        Ok(self.0)
    }
}

impl SerializeStruct for ShapeStruct {
    type Ok = String;
    type Error = ();
    fn serialize_field<T: Serialize + ?Sized>(&mut self, key: &'static str, value: &T) -> Result<(), ()> {
        if !self.1 {
            self.0.push(',');
        }
        self.1 = false;
        self.0.push_str(&format!("{key}={}", value.serialize(Shape)?));
        Ok(())
    }
    fn end(mut self) -> Result<String, ()> {
        self.0.push('}');
        Ok(self.0)
    }
}

fn shape<T: Serialize + ?Sized>(value: &T) -> String {
    value.serialize(Shape).unwrap()
}

// ---- The data model ---------------------------------------------------------------------

#[test]
fn integers_widen_to_i64_or_u64_and_strings_are_str() {
    assert_eq!(shape(&-3i8), "i64(-3)");
    assert_eq!(shape(&7i32), "i64(7)");
    assert_eq!(shape(&7u8), "u64(7)");
    assert_eq!(shape(&7usize), "u64(7)");
    assert_eq!(shape(&2.5f32), "f64(2.5)");
    assert_eq!(shape(&true), "bool(true)");
    assert_eq!(shape("hi"), "str(hi)");
    assert_eq!(shape(&String::from("hi")), "str(hi)");
}

#[test]
fn options_sequences_and_references_use_their_own_shapes() {
    assert_eq!(shape(&Some(1u32)), "some(u64(1))");
    assert_eq!(shape(&None::<u32>), "none");
    assert_eq!(shape(&vec![1i64, 2]), "seqSome(2)[i64(1);i64(2);]");
    assert_eq!(shape(&[true][..]), "seqSome(1)[bool(true);]");
    assert_eq!(shape(&&&5i64), "i64(5)");
}

#[test]
fn the_macro_describes_structs_and_unit_enums() {
    assert_eq!(shape(&Point { x: 1, y: -2 }), "struct Point/2{x=i64(1),y=i64(-2)}");
    assert_eq!(shape(&Kind::Pickup), "variant(Kind::Pickup)");
    assert_eq!(shape(&Empty {}), "struct Empty/0{}");
    assert_eq!(
        shape(&Renamed { order_id: 9, unit_price: 0.5 }),
        "struct Renamed/2{orderId=u64(9),unitPrice=f64(0.5)}"
    );
}

// ---- JSON -------------------------------------------------------------------------------

#[test]
fn json_scalars() {
    assert_eq!(to_json(&true).unwrap(), "true");
    assert_eq!(to_json(&-5i32).unwrap(), "-5");
    assert_eq!(to_json(&u64::MAX).unwrap(), "18446744073709551615");
    assert_eq!(to_json(&i64::MIN).unwrap(), "-9223372036854775808");
    assert_eq!(to_json(&1.5f64).unwrap(), "1.5");
    assert_eq!(to_json(&1.0f64).unwrap(), "1.0");
    assert_eq!(to_json(&None::<i32>).unwrap(), "null");
    assert_eq!(to_json("plain").unwrap(), "\"plain\"");
}

#[test]
fn json_escapes_strings() {
    let input = "a\"b\\c/\n\t\r\u{8}\u{c}\u{1}\u{1f}é😀";
    assert_eq!(to_json(input).unwrap(), "\"a\\\"b\\\\c/\\n\\t\\r\\b\\f\\u0001\\u001fé😀\"");
}

#[test]
fn json_rejects_nan_and_infinity_even_when_nested() {
    assert_eq!(to_json(&f64::NAN), Err(JsonError::NonFiniteFloat));
    assert_eq!(to_json(&f64::NEG_INFINITY), Err(JsonError::NonFiniteFloat));
    assert_eq!(to_json(&vec![1.0, f64::INFINITY]), Err(JsonError::NonFiniteFloat));
}

#[test]
fn json_sequences() {
    assert_eq!(to_json(&Vec::<i32>::new()).unwrap(), "[]");
    assert_eq!(to_json(&vec![Some(1), None, Some(3)]).unwrap(), "[1,null,3]");
    assert_eq!(to_json(&vec![vec!["a"], vec![], vec!["b", "c"]]).unwrap(), "[[\"a\"],[],[\"b\",\"c\"]]");
}

#[test]
fn json_structs_enums_and_renames() {
    assert_eq!(to_json(&Point { x: 1, y: -2 }).unwrap(), "{\"x\":1,\"y\":-2}");
    assert_eq!(to_json(&Empty {}).unwrap(), "{}");
    assert_eq!(to_json(&Kind::Delivery).unwrap(), "\"Delivery\"");
    assert_eq!(
        to_json(&Renamed { order_id: 7, unit_price: 2.0 }).unwrap(),
        "{\"orderId\":7,\"unitPrice\":2.0}"
    );
}

#[test]
fn json_nested_struct() {
    let order = Order {
        id: 42,
        kind: Kind::Pickup,
        coupon: Some("SAVE\"5".into()),
        path: vec![Point { x: 0, y: 0 }, Point { x: 3, y: 4 }],
        paid: false,
    };
    assert_eq!(
        to_json(&order).unwrap(),
        "{\"id\":42,\"kind\":\"Pickup\",\"coupon\":\"SAVE\\\"5\",\"path\":[{\"x\":0,\"y\":0},{\"x\":3,\"y\":4}],\"paid\":false}"
    );
    let none = Order { coupon: None, path: vec![], ..order };
    assert!(to_json(&none).unwrap().contains("\"coupon\":null,\"path\":[]"));
}

// ---- A property, proptest style, with a home-made generator -----------------------------

struct Rng(u64);

impl Rng {
    fn next(&mut self) -> u64 {
        // xorshift64*: deterministic, so a failure is reproducible.
        self.0 ^= self.0 >> 12;
        self.0 ^= self.0 << 25;
        self.0 ^= self.0 >> 27;
        self.0.wrapping_mul(0x2545_f491_4f6c_dd1d)
    }

    fn char(&mut self) -> char {
        const SPECIAL: [char; 8] = ['"', '\\', '/', '\n', '\u{0}', '\u{7f}', 'é', '😀'];
        match self.next() % 4 {
            0 => SPECIAL[(self.next() % 8) as usize],
            1 => char::from_u32((self.next() % 0x20) as u32).unwrap(),
            2 => char::from_u32(0x20 + (self.next() % 0x5f) as u32).unwrap(),
            _ => char::from_u32(0xa0 + (self.next() % 0x2000) as u32).unwrap_or('x'),
        }
    }
}

/// A tiny JSON string reader, the inverse the property needs.
fn unescape(json: &str) -> String {
    let inner = &json[1..json.len() - 1];
    let mut out = String::new();
    let mut chars = inner.chars();
    while let Some(c) = chars.next() {
        if c != '\\' {
            out.push(c);
            continue;
        }
        match chars.next().unwrap() {
            'n' => out.push('\n'),
            'r' => out.push('\r'),
            't' => out.push('\t'),
            'b' => out.push('\u{8}'),
            'f' => out.push('\u{c}'),
            'u' => {
                let hex: String = chars.by_ref().take(4).collect();
                out.push(char::from_u32(u32::from_str_radix(&hex, 16).unwrap()).unwrap());
            }
            other => out.push(other),
        }
    }
    out
}

#[test]
fn property_any_string_round_trips_and_has_no_raw_control_characters() {
    let mut rng = Rng(0x9e37_79b9_7f4a_7c15);
    for case in 0..500 {
        let len = (rng.next() % 24) as usize;
        let original: String = (0..len).map(|_| rng.char()).collect();
        let json = to_json(&original).unwrap();
        assert!(json.starts_with('"') && json.ends_with('"') && json.len() >= 2, "case {case}: {json:?}");
        assert!(!json.chars().any(|c| (c as u32) < 0x20), "case {case}: raw control character in {json:?}");
        assert_eq!(unescape(&json), original, "case {case}: {json:?}");
    }
}
