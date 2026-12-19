#include "cbuf.h"

#include <stdatomic.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

struct cbuf {
    uint8_t *data;
    size_t capacity;
    size_t head; /* the oldest byte */
    size_t len;
};

static atomic_long live_buffers;
static atomic_long live_strings;

cbuf *cbuf_new(size_t capacity, int *err) {
    if (capacity == 0 || capacity > 1048576) {
        if (err) *err = CBUF_INVALID;
        return NULL;
    }
    cbuf *b = malloc(sizeof *b);
    uint8_t *data = malloc(capacity);
    if (!b || !data) {
        free(b);
        free(data);
        if (err) *err = CBUF_NOMEM;
        return NULL;
    }
    b->data = data;
    b->capacity = capacity;
    b->head = 0;
    b->len = 0;
    atomic_fetch_add(&live_buffers, 1);
    if (err) *err = CBUF_OK;
    return b;
}

void cbuf_free(cbuf *b) {
    if (!b) return;
    memset(b->data, 0xDD, b->capacity);
    free(b->data);
    b->data = NULL;
    free(b);
    atomic_fetch_sub(&live_buffers, 1);
}

size_t cbuf_capacity(const cbuf *b) { return b->capacity; }
size_t cbuf_len(const cbuf *b) { return b->len; }

int cbuf_push(cbuf *b, const uint8_t *data, size_t len, size_t *written) {
    *written = 0;
    if (len > 0 && !data) return CBUF_INVALID;
    size_t room = b->capacity - b->len;
    size_t n = len < room ? len : room;
    for (size_t i = 0; i < n; i++) {
        b->data[(b->head + b->len + i) % b->capacity] = data[i];
    }
    b->len += n;
    *written = n;
    return (len > 0 && n == 0) ? CBUF_FULL : CBUF_OK;
}

int cbuf_pop(cbuf *b, uint8_t *out, size_t cap, size_t *read) {
    *read = 0;
    if (cap > 0 && !out) return CBUF_INVALID;
    if (b->len == 0) return CBUF_EMPTY;
    size_t n = cap < b->len ? cap : b->len;
    for (size_t i = 0; i < n; i++) {
        out[i] = b->data[(b->head + i) % b->capacity];
    }
    b->head = (b->head + n) % b->capacity;
    b->len -= n;
    *read = n;
    return CBUF_OK;
}

char *cbuf_describe(const cbuf *b) {
    char *s = malloc(64);
    if (!s) return NULL;
    snprintf(s, 64, "cbuf len=%zu cap=%zu", b->len, b->capacity);
    atomic_fetch_add(&live_strings, 1);
    return s;
}

void cbuf_string_free(char *s) {
    if (!s) return;
    atomic_fetch_sub(&live_strings, 1);
    free(s);
}

const char *cbuf_strerror(int code) {
    switch (code) {
        case CBUF_OK: return "ok";
        case CBUF_EMPTY: return "the buffer is empty";
        case CBUF_FULL: return "the buffer is full";
        case CBUF_INVALID: return "invalid argument";
        case CBUF_NOMEM: return "out of memory";
        default: return "unknown status";
    }
}

size_t cbuf_drain_lines(cbuf *b, cbuf_line_fn fn, void *ctx) {
    size_t calls = 0;
    uint8_t *line = malloc(b->capacity);
    if (!line) return 0;
    for (;;) {
        size_t end = 0;
        while (end < b->len && b->data[(b->head + end) % b->capacity] != '\n') end++;
        if (end == b->len) break; /* no complete line */
        for (size_t i = 0; i < end; i++) line[i] = b->data[(b->head + i) % b->capacity];
        b->head = (b->head + end + 1) % b->capacity;
        b->len -= end + 1;
        calls++;
        int stop = fn(line, end, ctx);
        memset(line, 0xDD, end); /* the line is only valid during the call */
        if (stop) break;
    }
    free(line);
    return calls;
}

long cbuf_live_buffers(void) { return atomic_load(&live_buffers); }
long cbuf_live_strings(void) { return atomic_load(&live_strings); }
