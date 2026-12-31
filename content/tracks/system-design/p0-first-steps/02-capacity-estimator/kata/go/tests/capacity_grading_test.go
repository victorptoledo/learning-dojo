package capacity_test

import (
	"math"
	"testing"
	"time"

	"dojo/capacity"
)

type number interface{ ~int64 | ~float64 }

// want fails the test unless the call returned this value and no error.
func want[T number](t *testing.T, name string, expected T) func(T, error) {
	return func(got T, err error) {
		t.Helper()
		if err != nil {
			t.Errorf("%s failed: %v", name, err)
		} else if math.Abs(float64(got)-float64(expected)) > 1e-12 {
			t.Errorf("%s = %v, want %v", name, got, expected)
		}
	}
}

func refused[T number](t *testing.T, name string) func(T, error) {
	return func(got T, err error) {
		t.Helper()
		if err == nil {
			t.Errorf("%s should be refused, got %v", name, got)
		}
	}
}

func TestRequestsPerSecondRoundUp(t *testing.T) {
	want[int64](t, "20 requests by 10 million users", 2315)(capacity.RequestsPerSecond(10_000_000, 20))
	want[int64](t, "one request a day", 1)(capacity.RequestsPerSecond(1, 1))
	want[int64](t, "no users", 0)(capacity.RequestsPerSecond(0, 50))
	want[int64](t, "86,400 requests", 1)(capacity.RequestsPerSecond(86_400, 1))
	want[int64](t, "86,401 requests", 2)(capacity.RequestsPerSecond(86_401, 1))
	refused[int64](t, "a negative count")(capacity.RequestsPerSecond(-1, 1))
}

func TestThePeakIsTheAverageTimesTheFactorRoundedUp(t *testing.T) {
	want[int64](t, "Peak(2315, 3)", 6945)(capacity.Peak(2315, 3))
	want[int64](t, "Peak(3, 1.2)", 4)(capacity.Peak(3, 1.2))
	want[int64](t, "Peak(10, 1)", 10)(capacity.Peak(10, 1))
	refused[int64](t, "a factor of 0.5")(capacity.Peak(10, 0.5))
}

func TestStorageCountsEveryReplicaAndRefusesToOverflow(t *testing.T) {
	want[int64](t, "a year of photos", 5_000_000*2_000_000*365*3)(capacity.StorageBytes(5_000_000, 2_000_000, 365, 3))
	want[int64](t, "no items", 0)(capacity.StorageBytes(0, 2_000_000, 365, 3))
	refused[int64](t, "an overflow")(capacity.StorageBytes(math.MaxInt64/2, 3, 1, 1))
	refused[int64](t, "a negative count")(capacity.StorageBytes(-1, 10, 1, 1))
}

func TestServersKeepHeadroomAndOneSpare(t *testing.T) {
	want[int64](t, "10 to stay under 70 %, plus a spare", 11)(capacity.ServersNeeded(7000, 1000, 70))
	want[int64](t, "full use", 8)(capacity.ServersNeeded(7000, 1000, 100))
	want[int64](t, "almost no traffic", 2)(capacity.ServersNeeded(1, 1000, 50))
	want[int64](t, "no traffic still keeps the spare", 1)(capacity.ServersNeeded(0, 1000, 50))
	refused[int64](t, "a server without capacity")(capacity.ServersNeeded(100, 0, 50))
	refused[int64](t, "0 % utilization")(capacity.ServersNeeded(100, 10, 0))
	refused[int64](t, "101 % utilization")(capacity.ServersNeeded(100, 10, 101))
}

func TestLittlesLawGivesTheRequestsInFlight(t *testing.T) {
	want[int64](t, "2000 rps for 50 ms", 100)(capacity.InFlight(2000, 50*time.Millisecond))
	want[int64](t, "7000 rps for 200 ms", 1400)(capacity.InFlight(7000, 200*time.Millisecond))
	want[int64](t, "a fraction of a request", 1)(capacity.InFlight(3, time.Millisecond))
	want[int64](t, "no traffic", 0)(capacity.InFlight(0, time.Second))
	refused[int64](t, "a negative latency")(capacity.InFlight(1, -time.Second))
}

func TestSerialComponentsMultiply(t *testing.T) {
	want(t, "three parts", 0.9999*0.999*0.9995)(capacity.Serial(0.9999, 0.999, 0.9995))
	want(t, "one part", 0.999)(capacity.Serial(0.999))
	refused[float64](t, "no parts")(capacity.Serial())
	refused[float64](t, "a percentage")(capacity.Serial(0.99, 99.9))
}

func TestParallelCopiesMultiplyTheUnavailability(t *testing.T) {
	want(t, "two copies", 0.9999)(capacity.Parallel(0.99, 2))
	want(t, "three copies", 0.999)(capacity.Parallel(0.9, 3))
	want(t, "one copy", 0.95)(capacity.Parallel(0.95, 1))
	refused[float64](t, "no copies")(capacity.Parallel(0.99, 0))
	refused[float64](t, "a negative availability")(capacity.Parallel(-0.1, 2))
}

func TestDowntimePerYearForTheUsualNines(t *testing.T) {
	want(t, "three nines", 8*time.Hour+45*time.Minute+36*time.Second)(capacity.DowntimePerYear(0.999))
	want(t, "four nines", 3154*time.Second)(capacity.DowntimePerYear(0.9999))
	want(t, "never up", 365*24*time.Hour)(capacity.DowntimePerYear(0))
	want(t, "never down", time.Duration(0))(capacity.DowntimePerYear(1))
	refused[time.Duration](t, "an availability of 1.5")(capacity.DowntimePerYear(1.5))
}
