# Image that checks TypeScript katas: the native TypeScript 7 compiler in strict mode, type-level
# tests and the node:test tests, offline. Node.js runs the .ts files directly (type stripping).
# Prints results in the `cargo test` format the dojo already reads (see report.mjs). A kata whose
# package.json has "workspaces" gets its workspace packages linked by name (link-workspaces.mjs).
FROM node:26-trixie-slim@sha256:a74d637856659a6f5bb7e8e815a0c9c0be1901711ae0d0279c1e8a53e8d0c27e

# Installed once at build time: checks run with --network none.
WORKDIR /opt/dojo
COPY package.json ./
RUN npm install --no-audit --no-fund \
    && npm cache clean --force

COPY check.sh report.mjs cargo-reporter.mjs link-workspaces.mjs tsconfig.dojo.json /opt/dojo/
RUN chmod 755 /opt/dojo/check.sh \
    && useradd --create-home --uid 10001 dojo \
    && mkdir /target \
    && chown dojo /target

ENV LANG=C.UTF-8 \
    TZ=UTC \
    NODE_ENV=test \
    NO_COLOR=1 \
    NODE_OPTIONS=--max-old-space-size=768

USER dojo
WORKDIR /work

CMD ["/opt/dojo/check.sh"]
