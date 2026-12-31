FROM alpine:3.24
RUN adduser -D postman && mkdir /data && chown postman:postman /data
VOLUME /data
COPY --chmod=755 worker.sh /usr/local/bin/worker.sh
USER postman
CMD ["worker.sh"]
