package articles_test

import (
	"testing"

	"dojo/articles"
)

func TestAnArticleHasAnETag(t *testing.T) {
	answer := send(t, articles.NewHandler(articles.NewStore()), "GET", "/articles/1", "").wantStatus(200)
	if answer.Header().Get("ETag") == "" {
		t.Error("there is no ETag")
	}
}
