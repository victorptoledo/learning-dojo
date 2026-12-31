# It works, and it gives the key away. todo: see README.md
FROM alpine:3.24
ENV SEAL_HINT=dojo-fake-seal-91f4
WORKDIR /letter
COPY letter.txt seal.key seal.sh ./
RUN sh seal.sh && rm seal.key seal.sh
CMD ["cat", "letter.txt", "letter.seal"]
