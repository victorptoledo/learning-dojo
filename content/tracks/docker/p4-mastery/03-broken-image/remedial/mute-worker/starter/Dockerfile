# Three faults. todo: find and fix them (see README.md)
FROM alpine:3.24
RUN adduser -D postman && mkdir /data
VOLUME /data
COPY --chmod=644 worker.sh /usr/local/bin/worker.sh
USER postman
CMD ["sh", "-c", "/usr/local/bin/worker.sh > /tmp/worker.log 2>&1; exit $?"]
