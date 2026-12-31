FROM alpine:3.24
RUN adduser -D -u 10001 baker
COPY bakery.sh /app/bakery.sh
USER baker
HEALTHCHECK --interval=2s --timeout=1s --retries=5 CMD ["test", "-f", "/tmp/hot"]
CMD ["sh", "/app/bakery.sh"]
