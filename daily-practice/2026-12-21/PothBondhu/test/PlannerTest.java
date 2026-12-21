import java.net.URI;
import java.util.*;

public class PlannerTest {
    static void check(boolean passed, String message) {
        if (!passed) throw new AssertionError(message);
    }

    public static void main(String[] args) {
        Planner planner = new Planner();
        var fastest = planner.find("mirpur", "nsu", Set.of(), false);
        check(fastest.size() == 3, "Three suggestions");
        check(fastest.get(0).minutes() == 47, "Fastest time");
        check(fastest.get(0).fare() == 60, "Fastest fare");
        var cheapest = planner.find("mirpur", "nsu", Set.of(), true);
        check(cheapest.get(0).fare() == 35, "Cheapest fare");
        check(cheapest.get(0).minutes() == 64, "Cheapest travel time");
        check(planner.find("mirpur", "nsu", Set.of(0), false).get(0).minutes() == 54, "Detour");
        check(planner.find("mirpur", "nsu", Set.of(0,3), false).isEmpty(), "No route");
        check(planner.find("nsu", "nsu", Set.of(), false).isEmpty(), "Same stop");

        Set<String> stops = new HashSet<>();
        for (var road : Planner.ROADS) {
            stops.add(road.a());
            stops.add(road.b());
        }
        int pairs = 0;
        for (String from : stops) {
            for (String to : stops) {
                if (from.equals(to)) continue;
                pairs++;
                for (boolean byFare : List.of(true, false)) {
                    var trips = planner.find(from, to, Set.of(), byFare);
                    check(!trips.isEmpty(), "Disconnected stops");
                    int last = 0;
                    for (var trip : trips) {
                        var path = trip.stops();
                        check(path.get(0).equals(from) && path.get(path.size()-1).equals(to), "Endpoints");
                        check(new HashSet<>(path).size() == path.size(), "Repeated stop");
                        int value = byFare ? trip.fare() : trip.minutes();
                        check(value >= last, "Incorrect sort");
                        last = value;
                    }
                }
            }
        }
        for (String query : List.of("from=x&to=nsu", "from=nsu&to=nsu", "from=ecb&to=nsu&closed=99")) {
            try {
                App.routes(URI.create("/routes?" + query));
                throw new AssertionError("Accepted " + query);
            } catch (IllegalArgumentException expected) {
                // Invalid input should be rejected.
            }
        }
        System.out.println("Passed both rankings for " + pairs + " stop pairs and all edge cases.");
    }
}
