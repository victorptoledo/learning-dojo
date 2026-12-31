# It works, and it ships the compiler. todo: two stages, the last one FROM scratch.
FROM golang:1.27-alpine
WORKDIR /src
COPY go.mod main.go ./
RUN go build -o /roman .
CMD ["/roman"]
