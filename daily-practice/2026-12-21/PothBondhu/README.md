# PothBondhu · পথবন্ধু

Compare trips to NSU on a fictional nine-stop Dhaka network. The map is a diagram. Connections, fares and durations are examples only. Do not use them for real travel.

## Run locally

With JDK 17 or newer on Linux or macOS, run these commands from this folder.

```sh
sh build.sh
java -jar PothBondhu.jar
```

If you already have the packaged JAR, skip the build step. Open [the planner](http://127.0.0.1:8080) in a browser. Stop the server with Ctrl+C. If port 8080 is busy, run `java -jar PothBondhu.jar 9090` and open http://127.0.0.1:9090 instead.

## Try a detour

1. Start with Mirpur 10 to NSU. The fastest option takes 47 minutes and costs ৳60.
2. Select Cheapest. The 64-minute option saves ৳25.
3. Switch back to Fastest. Mark Mirpur 10 – ECB as waterlogged. The fastest remaining route takes 54 minutes.
4. Select a different card to highlight its stops. Remove the restriction to restore all options.

The saved commute stores endpoints, language and sorting in this browser. Road restrictions disappear on reload. Nothing is sent to other users. There is no community verification or live transport feed.

## Read the code

Start with [Planner.java](src/Planner.java). A road connects two stops in both directions. The search follows one road at a time, skipping closed roads and previously visited stops. At the destination it saves a copy of the path. It then backs up one step and tries another road. This is depth-first search with backtracking.

For example, Mirpur 10 → ECB → Kuril → NSU adds 16 + 19 + 12 minutes. The planner sorts completed paths by time or fare and keeps the first three. Ties use the other measure. Enumerating paths can take factorial time in a dense network. Use a shortest-path algorithm and a bounded alternatives search before expanding citywide.

[App.java](src/App.java) starts a loopback-only HTTP server using the JDK. The browser requests [sample routes](http://127.0.0.1:8080/routes?from=mirpur&to=nsu&sort=time). Each response line contains minutes, fare and stop IDs. The optional closed parameter uses comma-separated zero-based road positions. [app.js](web/app.js) handles translation, form controls and map drawing.

[PlannerTest.java](test/PlannerTest.java) runs during the build. It checks both rankings across all 72 directed pairs, example prices and times, detours, unreachable destinations and invalid inputs. No external libraries are required.

## Help make the first real commute possible

We need evidence for a single direction of travel before adding real services. The first candidate is Mirpur 10 toward NSU. A direct bus is not assumed.

- [Choose a starter task or learn how to submit a pull request](CONTRIBUTING.md)
- [Propose a route with supporting evidence](https://github.com/try-legendary/python-Learning/issues/new?template=pothbondhu-route.yml)
- [Report a bug or suggest a feature](https://github.com/try-legendary/python-Learning/issues/new?title=%5BPothBondhu%5D%20)
- [See existing discussions](https://github.com/try-legendary/python-Learning/issues?q=is%3Aissue%20PothBondhu)

Run `sh check.sh` with JDK 17+, curl and a POSIX shell to check the Java code and the packaged HTTP endpoints.
