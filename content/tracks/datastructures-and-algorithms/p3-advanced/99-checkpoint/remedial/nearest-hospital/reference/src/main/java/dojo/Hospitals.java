package dojo;

import java.util.ArrayList;
import java.util.Arrays;
import java.util.Comparator;
import java.util.List;
import java.util.PriorityQueue;

/** Finds the nearest hospital of every town. */
public class Hospitals {
    public record Answer(int hospital, long minutes) {}

    private record Visit(int town, int hospital, long minutes) {}

    public static Answer[] nearest(int towns, int[][] roads, int[] hospitals) {
        List<List<int[]>> next = new ArrayList<>();
        for (int i = 0; i < towns; i++) {
            next.add(new ArrayList<>());
        }
        for (int[] road : roads) {
            next.get(road[0]).add(new int[] {road[1], road[2]});
            next.get(road[1]).add(new int[] {road[0], road[2]});
        }
        Answer[] answers = new Answer[towns];
        Comparator<Visit> order = Comparator.comparingLong(Visit::minutes).thenComparingInt(Visit::hospital);
        PriorityQueue<Visit> queue = new PriorityQueue<>(order);
        for (int hospital : hospitals) {
            queue.add(new Visit(hospital, hospital, 0));
        }
        while (!queue.isEmpty()) {
            Visit visit = queue.poll();
            if (answers[visit.town()] != null) {
                continue;
            }
            answers[visit.town()] = new Answer(visit.hospital(), visit.minutes());
            for (int[] road : next.get(visit.town())) {
                if (answers[road[0]] == null) {
                    queue.add(new Visit(road[0], visit.hospital(), visit.minutes() + road[1]));
                }
            }
        }
        return Arrays.stream(answers).map(answer -> answer == null ? new Answer(-1, -1) : answer).toArray(Answer[]::new);
    }
}
