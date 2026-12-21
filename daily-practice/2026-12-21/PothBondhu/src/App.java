import com.sun.net.httpserver.*;
import java.io.*;
import java.net.*;
import java.nio.charset.StandardCharsets;
import java.util.*;
import java.util.stream.Collectors;

public class App {
    public static void main(String[] args) throws IOException {
        int port = args.length == 0 ? 8080 : Integer.parseInt(args[0]);
        HttpServer server = HttpServer.create(new InetSocketAddress("127.0.0.1", port), 0);
        server.createContext("/", App::handle);
        server.start();
        System.out.println("Open http://127.0.0.1:" + server.getAddress().getPort());
    }

    private static void handle(HttpExchange request) throws IOException {
        try (request) {
            String path = request.getRequestURI().getPath();
            if (!request.getRequestMethod().equals("GET")) {
                request.sendResponseHeaders(405, -1);
                return;
            }
            try {
                switch (path) {
                    case "/", "/index.html" -> file(request, "/index.html", "text/html");
                    case "/app.js" -> file(request, path, "text/javascript");
                    case "/style.css" -> file(request, path, "text/css");
                    case "/roads" -> send(request, 200, Planner.ROADS.stream()
                        .map(r -> r.a() + "," + r.b()).collect(Collectors.joining("\n")));
                    case "/routes" -> send(request, 200, routes(request.getRequestURI()));
                    default -> send(request, 404, "Not found");
                }
            } catch (IllegalArgumentException error) {
                send(request, 400, "Invalid route parameters");
            }
        }
    }

    // Stop IDs are fixed ASCII words. One response line holds minutes, fare and stop IDs.
    static String routes(URI uri) {
        Map<String,String> query = new HashMap<>();
        if (uri.getRawQuery() == null) throw new IllegalArgumentException();
        for (String pair : uri.getRawQuery().split("&")) {
            String[] parts = pair.split("=", 2);
            if (parts.length != 2) throw new IllegalArgumentException();
            query.put(parts[0], URLDecoder.decode(parts[1], StandardCharsets.UTF_8));
        }
        String from = query.get("from");
        String to = query.get("to");
        String sort = query.getOrDefault("sort", "time");
        if (!known(from) || !known(to) || from.equals(to) ||
            !(sort.equals("time") || sort.equals("fare"))) throw new IllegalArgumentException();

        Set<Integer> closed = new HashSet<>();
        String ids = query.getOrDefault("closed", "");
        if (!ids.isEmpty()) {
            for (String id : ids.split(",", -1)) {
                int index = Integer.parseInt(id);
                if (index < 0 || index >= Planner.ROADS.size()) throw new IllegalArgumentException();
                closed.add(index);
            }
        }
        return new Planner().find(from, to, closed, sort.equals("fare")).stream()
            .map(t -> t.minutes() + "," + t.fare() + "," + String.join(",", t.stops()))
            .collect(Collectors.joining("\n"));
    }

    private static boolean known(String stop) {
        return Planner.ROADS.stream().anyMatch(r -> r.a().equals(stop) || r.b().equals(stop));
    }

    private static void file(HttpExchange request, String path, String type) throws IOException {
        try (InputStream input = App.class.getResourceAsStream(path)) {
            if (input == null) throw new FileNotFoundException(path);
            respond(request, 200, type, input.readAllBytes());
        }
    }

    private static void send(HttpExchange request, int code, String text) throws IOException {
        respond(request, code, "text/plain", text.getBytes(StandardCharsets.UTF_8));
    }

    private static void respond(HttpExchange request, int code, String type, byte[] data) throws IOException {
        request.getResponseHeaders().set("Content-Type", type + "; charset=utf-8");
        request.getResponseHeaders().set("Cache-Control", "no-store");
        request.sendResponseHeaders(code, data.length);
        request.getResponseBody().write(data);
    }
}
