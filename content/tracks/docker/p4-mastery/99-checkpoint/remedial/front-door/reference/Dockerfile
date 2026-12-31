FROM alpine:3.24
RUN adduser -D -u 10001 radio
COPY --chmod=755 entrypoint.sh radio.sh /usr/local/bin/
ENV STATION=jazz
USER radio
EXPOSE 8000
ENTRYPOINT ["entrypoint.sh"]
CMD ["radio.sh"]
