package dojo;

import java.util.Arrays;

/** Why rare slow answers matter when a page asks many servers. */
public class TailLatency {
    public static double average(int... millis) {
        return Arrays.stream(millis).average().orElseThrow(() -> new IllegalArgumentException("no values"));
    }

    public static int percentile(double p, int... millis) {
        if (millis.length == 0 || !(p >= 0 && p <= 100)) {
            throw new IllegalArgumentException("percentile " + p + " of " + millis.length + " values");
        }
        int[] sorted = millis.clone();
        Arrays.sort(sorted);
        // p * count first: 95 / 100.0 * 20 would be a little more than 19.
        int place = (int) Math.ceil(p * sorted.length / 100);
        return sorted[Math.max(1, place) - 1];
    }

    public static double slowPages(double slowServer, int servers) {
        return 1 - Math.pow(1 - slowServer, servers);
    }

    public static int mostServers(double slowServer, double slowPage) {
        int servers = 0;
        while (slowPages(slowServer, servers + 1) <= slowPage) {
            servers++;
        }
        return servers;
    }

    public static double slowAfterHedge(double slowServer) {
        return slowServer * slowServer;
    }
}
