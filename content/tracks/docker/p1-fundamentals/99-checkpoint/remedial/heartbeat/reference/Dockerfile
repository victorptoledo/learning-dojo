FROM alpine:3.24
ENV EVERY=2 \
    STATE=/state
WORKDIR /app
RUN mkdir /state
VOLUME /state
COPY words.txt ./
COPY beat.sh ./
CMD ["sh", "beat.sh"]
