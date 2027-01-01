package documents_test

import (
	"testing"

	"dojo/documents"
)

func TestADocumentComesWithAnETag(t *testing.T) {
	api := documents.NewHandler(documents.NewStore())
	if etag := send(t, api, "GET", "/documents/readme", "").wantStatus(200).Header().Get("ETag"); etag == "" {
		t.Error("there is no ETag")
	}
}

func TestTheSameETagBackIsA304(t *testing.T) {
	api := documents.NewHandler(documents.NewStore())
	etag := send(t, api, "GET", "/documents/license", "").Header().Get("ETag")
	send(t, api, "GET", "/documents/license", "", "If-None-Match", etag).wantStatus(304)
}
