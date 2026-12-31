# Image that checks Rust katas: cargo test today, clippy and rustfmt for the review layer (M5).
FROM rust:1.100-slim@sha256:ad7ede69a91f2774ba938f9beeb7971568f056854f269b7be7b27cfb4d72062e

RUN rustup component add clippy rustfmt

# Checks run as an unprivileged user; build output goes to a cached volume at /target.
RUN useradd --create-home --uid 10001 dojo \
    && mkdir /target \
    && chown dojo /target

ENV CARGO_TARGET_DIR=/target \
    CARGO_TERM_COLOR=never

USER dojo
WORKDIR /work

CMD ["cargo", "test", "--offline", "--no-fail-fast", "--color", "never"]
