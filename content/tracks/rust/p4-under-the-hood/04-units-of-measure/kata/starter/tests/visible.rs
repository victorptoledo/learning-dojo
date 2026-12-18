use kata::{Meters, MetersPerSecond, Seconds, polyline, qty};

#[test]
fn speed_is_distance_over_time() {
    let speed: MetersPerSecond = Meters(100.0) / Seconds(8.0);
    assert_eq!(speed, MetersPerSecond(12.5));
    assert_eq!(format!("{speed}"), "12.5 m/s");
}

#[test]
fn a_polyline_from_the_macro() {
    let line = polyline![(0, 0), (3, 4), (3, 10)];
    assert_eq!(line.length(), qty!(11 m));
}
