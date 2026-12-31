FROM alpine:3.24
ENV DIGITS=1
WORKDIR /tool
COPY . .
COPY --chmod=755 miles.sh ./
ENTRYPOINT ["/tool/miles.sh"]
CMD ["1"]
