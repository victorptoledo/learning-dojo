package links_test

import (
	"fmt"
	"testing"

	"dojo/links"
)

func TestAShortLinkRedirects(t *testing.T) {
	handler := links.NewHandler(links.NewShortener())
	created := send(t, handler, "POST", "/links", `{"url": "https://example.com"}`).wantStatus(201)
	send(t, handler, "GET", fmt.Sprintf("/%v", created.at("code")), "").wantStatus(302)
}
