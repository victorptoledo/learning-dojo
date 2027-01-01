package desk

// Request is a request to the articles API. Token is the bearer token, Body the article's title
// for POST, PUT and PATCH, and IfMatch the If-Match header; each is "" when there is none.
type Request struct {
	Method, Path, Token, Body, IfMatch string
}

// Response is a status, the headers and a body.
type Response struct {
	Status  int
	Headers map[string]string
	Body    string
}
