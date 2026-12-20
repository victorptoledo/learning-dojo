# Pantry Modules

The previous lesson showed `mod`, `pub`, `use` and the three kinds of tests. Here you apply
them to code that already works but lives in a single `lib.rs`: a tiny pantry inventory that
parses weights and tracks what expires. You split it into modules, keep a small public API,
add kilograms to the weight parser, and leave behind tests in all three places: a unit test
module, a doc test and the integration tests in `tests/`. Press **Enter** to create the kata
folder and open it.
