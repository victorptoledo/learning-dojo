//! Compiles the C library in csrc/ with the system's C compiler (cc) and archiver (ar), and
//! links it statically. Given: you do not need to change it.
use std::env;
use std::path::PathBuf;
use std::process::Command;

fn run(command: &mut Command) {
    let status = command
        .status()
        .unwrap_or_else(|e| panic!("cannot run {command:?}: {e}"));
    assert!(status.success(), "{command:?} failed");
}

fn main() {
    let out = PathBuf::from(env::var("OUT_DIR").expect("OUT_DIR"));
    let object = out.join("cbuf.o");
    run(Command::new("cc")
        .args([
            "-std=c11",
            "-O2",
            "-Wall",
            "-Wextra",
            "-Werror",
            "-fPIC",
            "-c",
            "csrc/cbuf.c",
            "-o",
        ])
        .arg(&object));
    run(Command::new("ar")
        .arg("crs")
        .arg(out.join("libcbuf.a"))
        .arg(&object));
    println!("cargo:rustc-link-search=native={}", out.display());
    println!("cargo:rustc-link-lib=static=cbuf");
    println!("cargo:rerun-if-changed=csrc/cbuf.c");
    println!("cargo:rerun-if-changed=csrc/cbuf.h");
}
