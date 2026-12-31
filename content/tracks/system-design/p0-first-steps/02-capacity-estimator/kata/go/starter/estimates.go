package capacity

import (
	"time"
)

// RequestsPerSecond is the average load over a 86,400-second day, rounded up.
func RequestsPerSecond(dailyUsers, requestsPerUserPerDay int64) (int64, error) {
	panic("todo requests per second")
}

// Peak is average × factor, rounded up (factor at least 1).
func Peak(average int64, factor float64) (int64, error) {
	panic("todo peak")
}

// StorageBytes is the total stored over the days, every replica counted.
func StorageBytes(itemsPerDay, bytesPerItem, days, replicas int64) (int64, error) {
	panic("todo storage")
}

// ServersNeeded keeps every server under the utilization at peak, plus one spare.
func ServersNeeded(peakRPS, rpsPerServer, maxUtilizationPercent int64) (int64, error) {
	panic("todo servers")
}

// InFlight is Little's law: requests in flight = throughput × latency, rounded up.
func InFlight(rps int64, latency time.Duration) (int64, error) {
	panic("todo in flight")
}
