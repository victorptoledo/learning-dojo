/* cbuf: a byte ring buffer in C. Given: you write the Rust bindings, not this file. */
#ifndef CBUF_H
#define CBUF_H

#include <stddef.h>
#include <stdint.h>

typedef struct cbuf cbuf;

enum { CBUF_OK = 0, CBUF_EMPTY = 1, CBUF_FULL = 2, CBUF_INVALID = 3, CBUF_NOMEM = 4 };

/* A new buffer of 1 to 1048576 bytes, or NULL with *err set (err may be NULL). */
cbuf *cbuf_new(size_t capacity, int *err);
/* Frees the buffer; NULL does nothing. */
void cbuf_free(cbuf *b);

size_t cbuf_capacity(const cbuf *b);
size_t cbuf_len(const cbuf *b);

/* Copies as many of the len bytes as fit; *written says how many. CBUF_FULL when len > 0 and
   nothing fit; CBUF_INVALID when data is NULL and len > 0. */
int cbuf_push(cbuf *b, const uint8_t *data, size_t len, size_t *written);
/* Moves up to cap bytes, oldest first, into out; *read says how many. CBUF_EMPTY when the
   buffer is empty; CBUF_INVALID when out is NULL and cap > 0. */
int cbuf_pop(cbuf *b, uint8_t *out, size_t cap, size_t *read);

/* "cbuf len=3 cap=8", allocated: free it with cbuf_string_free. NULL when memory runs out. */
char *cbuf_describe(const cbuf *b);
void cbuf_string_free(char *s);

/* A static message for a status code ("unknown status" for any other value). Never free it. */
const char *cbuf_strerror(int code);

/* Calls fn(line, len, ctx) for every complete line ('\n' excluded) at the front of the
   buffer, consuming each line before the call. Stops after a call that returns non-zero.
   An incomplete last line stays in the buffer. Returns the number of calls made. */
typedef int (*cbuf_line_fn)(const uint8_t *line, size_t len, void *ctx);
size_t cbuf_drain_lines(cbuf *b, cbuf_line_fn fn, void *ctx);

/* How many buffers and strings are alive: the tests use them to find leaks. */
long cbuf_live_buffers(void);
long cbuf_live_strings(void);

#endif
