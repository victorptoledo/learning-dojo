package capacity

import (
	"errors"
	"fmt"
	"math"
	"time"
)

const secondsPerDay = 86_400

// RequestsPerSecond is the average load over a 86,400-second day, rounded up.
func RequestsPerSecond(dailyUsers, requestsPerUserPerDay int64) (int64, error) {
	total, err := product(dailyUsers, requestsPerUserPerDay)
	if err != nil {
		return 0, err
	}
	return ceilDiv(total, secondsPerDay), nil
}

// Peak is average × factor, rounded up (factor at least 1).
func Peak(average int64, factor float64) (int64, error) {
	if average < 0 {
		return 0, errors.New("the average cannot be negative")
	}
	if !(factor >= 1) {
		return 0, errors.New("the peak factor must be at least 1")
	}
	return int64(math.Ceil(float64(average) * factor)), nil
}

// StorageBytes is the total stored over the days, every replica counted.
func StorageBytes(itemsPerDay, bytesPerItem, days, replicas int64) (int64, error) {
	return product(itemsPerDay, bytesPerItem, days, replicas)
}

// ServersNeeded keeps every server under the utilization at peak, plus one spare.
func ServersNeeded(peakRPS, rpsPerServer, maxUtilizationPercent int64) (int64, error) {
	if rpsPerServer < 1 {
		return 0, errors.New("a server must handle at least 1 request per second")
	}
	if maxUtilizationPercent < 1 || maxUtilizationPercent > 100 {
		return 0, errors.New("utilization must be between 1 and 100 percent")
	}
	load, err := product(peakRPS, 100)
	if err != nil {
		return 0, err
	}
	usable, err := product(rpsPerServer, maxUtilizationPercent)
	if err != nil {
		return 0, err
	}
	return ceilDiv(load, usable) + 1, nil
}

// InFlight is Little's law: requests in flight = throughput × latency, rounded up.
func InFlight(rps int64, latency time.Duration) (int64, error) {
	total, err := product(rps, int64(latency))
	if err != nil {
		return 0, err
	}
	return ceilDiv(total, int64(time.Second)), nil
}

// product multiplies counts, refusing negative ones and results that overflow.
func product(factors ...int64) (int64, error) {
	result := int64(1)
	for _, factor := range factors {
		if factor < 0 {
			return 0, fmt.Errorf("counts cannot be negative: %d", factor)
		}
		if factor > 0 && result > math.MaxInt64/factor {
			return 0, errors.New("the result does not fit an int64")
		}
		result *= factor
	}
	return result, nil
}

func ceilDiv(a, b int64) int64 {
	if a%b == 0 {
		return a / b
	}
	return a/b + 1
}
