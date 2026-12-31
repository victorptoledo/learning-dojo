# Image that checks SQL katas on PostgreSQL 19, offline.
# check.sh starts a throwaway server, loads the kata's fixture, runs the SQL tests through the
# `dojo` schema (dojo.sql) and prints the results in the `cargo test` format the dojo reads.
# `play` opens psql on the same database so a learner can try queries without installing anything.
FROM debian:trixie-slim@sha256:faa19aad47c2bab02ff384beff2e98af8a452d6a089015a639b502e123d48979

# Debian 13 ships PostgreSQL 17 only, so the server comes from the PostgreSQL project's own
# apt repository (apt.postgresql.org), added with the script postgresql-common provides.
# Debian creates a "main" cluster when the server is installed; the dojo makes its own.
RUN mkdir -p /etc/postgresql-common \
    && echo "create_main_cluster = false" > /etc/postgresql-common/createcluster.conf \
    && apt-get update \
    && apt-get install -y --no-install-recommends ca-certificates postgresql-common \
    && /usr/share/postgresql-common/pgdg/apt.postgresql.org.sh -y \
    && apt-get install -y --no-install-recommends postgresql-19 postgresql-client-19 less \
    && rm -rf /var/lib/apt/lists/*

COPY check.sh play.sh pg.sh dojo.sql /opt/dojo/
RUN chmod 755 /opt/dojo/check.sh /opt/dojo/play.sh \
    && ln -s /opt/dojo/play.sh /usr/local/bin/play \
    && useradd --create-home --uid 10001 dojo \
    && mkdir -p /var/lib/dojo /target \
    && chown dojo /var/lib/dojo /target

ENV PATH=/usr/lib/postgresql/19/bin:$PATH \
    PGDATA=/var/lib/dojo/pgdata \
    PGHOST=/tmp \
    PGUSER=dojo \
    LANG=C.UTF-8 \
    TZ=UTC

USER dojo
# The cluster is created once here; every container starts from this pristine copy.
RUN initdb --auth=trust --encoding=UTF8 --locale=C.UTF-8 --username=dojo > /dev/null

WORKDIR /work

CMD ["/opt/dojo/check.sh"]
