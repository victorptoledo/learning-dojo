package weather_test

import (
	"context"
	"testing"
	"time"

	"dojo/weather"
)

func TestAskReturnsTheTemperature(t *testing.T) {
	station := func(context.Context) (float64, error) { return 21.5, nil }
	if got, err := weather.Ask(t.Context(), station, time.Second); got != 21.5 || err != nil {
		t.Errorf("Ask = %v, %v, want 21.5, nil", got, err)
	}
}
