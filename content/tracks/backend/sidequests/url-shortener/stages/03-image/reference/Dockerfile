FROM golang:1.27-alpine AS build
WORKDIR /src
COPY go.mod ./
COPY *.go ./
COPY cmd ./cmd
RUN CGO_ENABLED=0 go build -trimpath -ldflags="-s -w" -o /out/shortener ./cmd/shortener \
    && mkdir -p /out/data

FROM scratch
COPY --from=build /out/shortener /shortener
COPY --from=build --chown=10001:10001 /out/data /data
USER 10001:10001
ENV PORT=8080 \
    DATA_FILE=/data/links.jsonl
EXPOSE 8080
VOLUME ["/data"]
HEALTHCHECK --interval=5s --timeout=3s --retries=3 CMD ["/shortener", "-healthcheck"]
ENTRYPOINT ["/shortener"]
