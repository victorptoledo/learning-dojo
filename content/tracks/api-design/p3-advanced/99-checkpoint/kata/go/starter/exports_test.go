package exports_test

import (
	"net/http"
	"testing"

	"dojo/exports"
)

// A few of the rules, to start from. They fail until the API follows the README.

func visibleAPI() (http.Handler, *exports.Partners) {
	ticker, partners := exports.NewTicker(), exports.NewPartners()
	jobs := exports.NewBackgroundJobs(ticker)
	return exports.NewHandler(partners, &exports.Exporter{}, jobs, &exports.WebhookSender{}, ticker), partners
}

func TestAnExportRunsInTheBackground(t *testing.T) {
	api, partners := visibleAPI()
	acme := partners.Register("acme-test", "exports:read", "exports:write")
	body := `{"dataset": "orders", "format": "csv"}`
	answer := send(t, api, "POST", "/exports", body, "Authorization", "Bearer "+acme.APIKey)
	answer.wantStatus(202).want("RUNNING", "status")
	if answer.Header().Get("Location") == "" {
		t.Error("there is no Location")
	}
}

func TestNoKeyIs401(t *testing.T) {
	api, _ := visibleAPI()
	answer := send(t, api, "GET", "/exports/exp_1", "").wantStatus(401)
	if answer.Header().Get("WWW-Authenticate") == "" {
		t.Error("there is no WWW-Authenticate")
	}
}
