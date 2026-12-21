import java.util.*;

public class Planner {
    // Each row is a two-way connection. Times and fares are invented for practice.
    public record Road(String a, String b, int minutes, int fare) {
        String otherEnd(String stop) {
            if (a.equals(stop)) return b;
            if (b.equals(stop)) return a;
            return null;
        }
    }

    public static final List<Road> ROADS = List.of(
        new Road("mirpur", "ecb", 16, 20),
        new Road("ecb", "kuril", 19, 25),
        new Road("kuril", "nsu", 12, 15),
        new Road("mirpur", "banani", 24, 15),
        new Road("banani", "kuril", 18, 15),
        new Road("banani", "badda", 22, 10),
        new Road("badda", "nsu", 18, 10),
        new Road("uttara", "airport", 14, 15),
        new Road("airport", "kuril", 17, 20),
        new Road("airport", "ecb", 22, 15),
        new Road("rampura", "badda", 15, 10)
    );

    public record Trip(List<String> stops, int minutes, int fare) {}

    public List<Trip> find(String start, String end, Set<Integer> closed, boolean cheapest) {
        List<Trip> trips = new ArrayList<>();
        if (start.equals(end)) return trips;
        explore(new ArrayList<>(List.of(start)), end, closed, 0, 0, trips);

        Comparator<Trip> time = Comparator.comparingInt(Trip::minutes);
        Comparator<Trip> cost = Comparator.comparingInt(Trip::fare);
        trips.sort(cheapest ? cost.thenComparing(time) : time.thenComparing(cost));
        return trips.stream().limit(3).toList();
    }

    // Try each possible next stop. Never visit a stop twice on the same trip.
    // This is easy to follow for nine stops. Larger networks need a different search.
    private void explore(List<String> path, String end, Set<Integer> closed,
                         int minutes, int fare, List<Trip> trips) {
        String here = path.get(path.size() - 1);
        if (here.equals(end)) {
            trips.add(new Trip(List.copyOf(path), minutes, fare));
            return;
        }
        for (int i = 0; i < ROADS.size(); i++) {
            if (closed.contains(i)) continue;
            Road road = ROADS.get(i);
            String next = road.otherEnd(here);
            if (next == null || path.contains(next)) continue;

            path.add(next);
            explore(path, end, closed, minutes + road.minutes(), fare + road.fare(), trips);
            path.remove(path.size() - 1); // Backtrack before trying another road.
        }
    }
}
