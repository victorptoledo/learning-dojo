# It works, but it says "stamp dev". todo: see README.md
FROM golang:1.27-alpine AS build
WORKDIR /src
COPY . .
RUN CGO_ENABLED=0 go build -o /out/stamp .

FROM alpine:3.24
COPY --from=build /out/stamp /usr/local/bin/stamp
CMD ["stamp"]
