FROM alpine:3.24 AS seal
WORKDIR /work
COPY letter.txt seal.key seal.sh ./
RUN sh seal.sh

FROM alpine:3.24
WORKDIR /letter
COPY --from=seal /work/letter.txt /work/letter.seal ./
CMD ["cat", "letter.txt", "letter.seal"]
