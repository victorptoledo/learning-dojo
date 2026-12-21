//! Embeds the Dojo icon (assets/dojo.ico) in dojo.exe, so Explorer, the
//! taskbar and shortcuts show it. Only on Windows targets; elsewhere it does nothing.

fn main() {
    println!("cargo:rerun-if-changed=assets/dojo.ico");
    if std::env::var("CARGO_CFG_TARGET_OS").as_deref() == Ok("windows") {
        embed_icon();
    }
}

#[cfg(windows)]
fn embed_icon() {
    let mut res = winresource::WindowsResource::new();
    res.set_icon("assets/dojo.ico");
    if let Err(err) = res.compile() {
        // A missing resource compiler should not break the build: warn and go on.
        println!("cargo:warning=dojo icon not embedded: {err}");
    }
}

#[cfg(not(windows))]
fn embed_icon() {}
