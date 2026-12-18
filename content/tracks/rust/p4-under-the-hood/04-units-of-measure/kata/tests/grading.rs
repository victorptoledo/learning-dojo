use kata::{Meters, MetersPerSecond, Point, Polyline, Seconds, polyline, qty};

#[test]
fn same_units_add_subtract_and_negate() {
    assert_eq!(Meters(1.5) + Meters(2.0), Meters(3.5));
    assert_eq!(Seconds(10.0) - Seconds(4.0), Seconds(6.0));
    assert_eq!(-MetersPerSecond(2.0), MetersPerSecond(-2.0));
    assert!(Meters(1.0) < Meters(2.0));
}

#[test]
fn scaling_by_a_number_works_on_both_sides() {
    assert_eq!(Meters(2.0) * 3.0, Meters(6.0));
    assert_eq!(0.5 * Seconds(8.0), Seconds(4.0));
    assert_eq!(MetersPerSecond(3.0) * 2.0, MetersPerSecond(6.0));
}

#[test]
fn units_combine_by_division_and_multiplication() {
    let speed = Meters(42.195) / Seconds(10.0);
    assert_eq!(speed, MetersPerSecond(4.2195));
    let distance: Meters = MetersPerSecond(4.0) * Seconds(2.5);
    assert_eq!(distance, Meters(10.0));
    let ratio: f64 = Meters(3.0) / Meters(12.0);
    assert_eq!(ratio, 0.25);
}

#[test]
fn units_sum_from_values_and_references() {
    let laps = vec![Seconds(61.0), Seconds(59.5), Seconds(60.25)];
    let by_ref: Seconds = laps.iter().sum();
    let by_value: Seconds = laps.into_iter().sum();
    assert_eq!(by_ref, Seconds(180.75));
    assert_eq!(by_value, Seconds(180.75));
    let none: Meters = Vec::<Meters>::new().into_iter().sum();
    assert_eq!(none, Meters(0.0));
}

#[test]
fn display_shows_the_symbol_and_honours_precision() {
    assert_eq!(Meters(3.5).to_string(), "3.5 m");
    assert_eq!(Seconds(2.0).to_string(), "2 s");
    assert_eq!(format!("{:.2}", MetersPerSecond(1.0 / 3.0)), "0.33 m/s");
    assert_eq!(format!("{:.1}", Meters(-0.25)), "-0.2 m");
}

#[test]
fn qty_builds_each_unit_from_a_literal() {
    assert_eq!(qty!(3 m), Meters(3.0));
    assert_eq!(qty!(2.5 s), Seconds(2.5));
    assert_eq!(qty!(1.5 m / s), MetersPerSecond(1.5));
    assert_eq!(qty!(1.5 m/s), MetersPerSecond(1.5));
    assert_eq!(qty!(-4 m), Meters(-4.0));
    assert_eq!(qty!(-1 s), Seconds(-1.0));
    assert_eq!(qty!(100 m) / qty!(10 s), qty!(10 m/s));
}

#[test]
fn polyline_macro_takes_expressions_and_a_trailing_comma() {
    let empty: Polyline = polyline![];
    assert!(empty.is_empty());
    let side = 2;
    let square = polyline![(0, 0), (side, 0), (side, side), (0, side), (0, 0),];
    assert_eq!(square.len(), 5);
    assert_eq!(square[2], Point::new(2.0, 2.0));
    assert_eq!(square.length(), Meters(8.0));
    let single = polyline![(1.5, -2.5)];
    assert_eq!(single.length(), Meters(0.0));
    assert_eq!(single[0].x, Meters(1.5));
}

#[test]
fn segments_is_an_exact_size_iterator_of_lengths() {
    let line = polyline![(0, 0), (3, 4), (3, 10), (0, 6)];
    let mut segments = line.segments();
    assert_eq!(segments.len(), 3);
    assert_eq!(segments.next(), Some(Meters(5.0)));
    assert_eq!(segments.len(), 2);
    let rest: Vec<Meters> = segments.collect();
    assert_eq!(rest, vec![Meters(6.0), Meters(5.0)]);
    assert_eq!(Polyline::new().segments().len(), 0);
    assert_eq!(polyline![(1, 1)].segments().next(), None);
}

#[test]
fn polylines_iterate_by_reference_and_by_value_and_collect() {
    let line = polyline![(0, 0), (1, 0), (1, 1)];
    let mut xs = Vec::new();
    for point in &line {
        xs.push(point.x);
    }
    assert_eq!(xs, vec![Meters(0.0), Meters(1.0), Meters(1.0)]);
    let shifted: Polyline = line.into_iter().map(|p| Point { x: p.x + Meters(10.0), y: p.y }).collect();
    assert_eq!(shifted[0], Point::new(10.0, 0.0));
    assert_eq!(shifted.length(), Meters(2.0));
}

#[test]
#[should_panic]
fn indexing_out_of_range_panics() {
    let line = polyline![(0, 0)];
    let _ = line[1];
}

#[test]
fn a_run_report_reads_like_physics() {
    let route = polyline![(0, 0), (300, 400), (300, 1000)];
    let laps = [Seconds(150.0), Seconds(125.0)];
    let time: Seconds = laps.iter().sum();
    let pace = route.length() / time;
    assert_eq!(format!("{pace:.2}"), "4.00 m/s");
    assert_eq!(pace * Seconds(60.0), Meters(240.0));
}
