FROM alpine:3.24@sha256:f59abe656b692d901e184be3445e084786602108599d2a51d229c0f5a48c71bf
ARG VERSION=1.2.0
LABEL org.opencontainers.image.version="${VERSION}" \
      org.opencontainers.image.source="https://git.dojo.example/tools/door"
ENV PASSWORD_FILE=/run/secrets/door_password
COPY door.sh /app/door.sh
USER 10001:10001
CMD ["sh", "/app/door.sh"]
