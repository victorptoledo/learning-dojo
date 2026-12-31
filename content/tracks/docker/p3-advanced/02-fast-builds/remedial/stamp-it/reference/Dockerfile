ARG VERSION=2.5.0

FROM golang:1.27-alpine AS build
ARG VERSION
WORKDIR /src
COPY go.mod ./
COPY main.go ./
RUN --mount=type=cache,target=/root/.cache/go-build \
    CGO_ENABLED=0 go build -ldflags="-X main.version=${VERSION}" -o /out/stamp .

FROM alpine:3.24
ARG VERSION
LABEL org.opencontainers.image.version="${VERSION}"
COPY --from=build /out/stamp /usr/local/bin/stamp
CMD ["stamp"]
