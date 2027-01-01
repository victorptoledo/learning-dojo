package exports

import (
	"crypto/hmac"
	"crypto/sha256"
	"encoding/base64"
	"encoding/json"
	"fmt"
	"log"
	"net/http"
	"strconv"
	"strings"
	"sync/atomic"
	"time"
)

var retryDelays = []time.Duration{10 * time.Second, 20 * time.Second, 40 * time.Second, 80 * time.Second}

// webhookPublisher sends signed webhooks (Standard Webhooks), delivered at least once with
// exponential backoff.
type webhookPublisher struct {
	sender *WebhookSender
	jobs   *BackgroundJobs
	ticker *Ticker
	events atomic.Int64
}

type event struct {
	ID        string    `json:"id"`
	Type      string    `json:"type"`
	CreatedAt time.Time `json:"createdAt"`
	Data      eventData `json:"data"`
}

type eventData struct {
	ExportID  string `json:"exportId"`
	Status    string `json:"status"`
	ResultURL string `json:"resultUrl,omitempty"`
}

func (p *webhookPublisher) publish(partner Partner, kind string, data eventData) {
	event := event{fmt.Sprintf("evt_%d", p.events.Add(1)), kind, p.ticker.Now(), data}
	body, err := json.Marshal(event)
	if err != nil {
		log.Printf("cannot encode the event %s: %v", event.ID, err)
		return
	}
	p.attempt(partner, event.ID, string(body), 0)
}

func (p *webhookPublisher) attempt(partner Partner, eventID, body string, retries int) {
	timestamp := strconv.FormatInt(p.ticker.Now().Unix(), 10)
	signature, err := sign(partner.WebhookSecret, eventID+"."+timestamp+"."+body)
	if err != nil {
		log.Printf("cannot sign for %s: %v", partner.ID, err)
		return
	}
	headers := http.Header{}
	headers.Set("Content-Type", "application/json")
	headers.Set("Webhook-Id", eventID)
	headers.Set("Webhook-Timestamp", timestamp)
	headers.Set("Webhook-Signature", signature)
	status := p.sender.Deliver(partner.ID, headers, body)
	if status/100 != 2 && retries < len(retryDelays) {
		p.jobs.Schedule(retryDelays[retries], func() { p.attempt(partner, eventID, body, retries+1) })
	}
}

// sign signs "<id>.<timestamp>.<body>", with the exact body you send.
func sign(secret, content string) (string, error) {
	key, err := base64.StdEncoding.DecodeString(strings.TrimPrefix(secret, "whsec_"))
	if err != nil {
		return "", err
	}
	mac := hmac.New(sha256.New, key)
	mac.Write([]byte(content))
	return "v1," + base64.StdEncoding.EncodeToString(mac.Sum(nil)), nil
}
