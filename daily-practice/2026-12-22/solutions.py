"""Course Path • Four original Python exercises and an offline CLI.

Run python solutions.py --test or python solutions.py courses.json
Use --completed COURSE for each course you have already passed.
Every course takes one term. All prerequisites must finish before enrollment.
Assumes unlimited seats and no credit limit. Requires Python 3.9+.
"""
import argparse
import json
import unittest
from graphlib import TopologicalSorter, CycleError


def prerequisites(data):
    """1. Validate a catalog and collapse duplicate edges in O(V + E)."""
    if not isinstance(data, dict):
        raise ValueError("Expected a JSON object")
    graph = {}
    for course, needs in data.items():
        if not isinstance(course, str) or not course.strip() or not isinstance(needs, list):
            raise ValueError(f"Invalid course entry: {course!r}")
        for name in needs:
            if not isinstance(name, str) or name not in data:
                raise ValueError(f"Unknown prerequisite for {course}: {name!r}")
        graph[course] = set(needs)
    return graph


def terms(graph):
    """2. Group courses by earliest term. O(E + V log V) including sorting."""
    sorter = TopologicalSorter(graph)
    try:
        sorter.prepare()
    except CycleError as error:
        raise ValueError("Cycle: " + " -> ".join(error.args[1])) from error
    result = []
    while sorter.is_active():
        # Mark the whole batch done together so dependents wait one term.
        batch = sorted(sorter.get_ready())
        result.append(batch)
        sorter.done(*batch)
    return result


def critical_path(graph, schedule):
    """3. Reconstruct a longest chain via one parent per course. O(V + E)."""
    depth, parent = {}, {}
    for batch in schedule:
        for course in batch:
            # Prefer alphabetically first among equally long predecessors.
            best = min(graph[course], key=lambda p: (-depth[p], p), default=None)
            parent[course] = best
            depth[course] = depth.get(best, 0) + 1
    end = min(depth, key=lambda p: (-depth[p], p), default=None)
    path = []
    while end is not None:
        path.append(end)
        end = parent[end]
    return path[::-1]


def remaining_courses(graph, completed):
    """Remove completed courses and the prerequisites they satisfy."""
    completed = set(completed)
    unknown = completed - graph.keys()
    if unknown:
        raise ValueError("Unknown completed courses: " + ", ".join(sorted(unknown)))
    for course in sorted(completed):
        unmet = graph[course] - completed
        if unmet:
            raise ValueError(
                f"Completed course {course!r} has unlisted prerequisites: "
                + ", ".join(sorted(unmet))
            )
    return {course: needs - completed for course, needs in graph.items()
            if course not in completed}


def affected(graph, missing):
    """4. Find all downstream courses blocked by one absence. O(V + E)."""
    if missing not in graph:
        raise ValueError(f"Unknown course: {missing}")
    children = {name: [] for name in graph}
    for course, needs in graph.items():
        for name in needs:
            children[name].append(course)
    seen, stack = {missing}, [missing]
    while stack:
        for child in children[stack.pop()]:
            if child not in seen:
                seen.add(child)
                stack.append(child)
    return seen - {missing}


class Checks(unittest.TestCase):
    graph = prerequisites({"A": [], "B": ["A"], "C": ["A"], "D": ["C", "B"], "E": []})

    def test_duplicates(self):
        self.assertEqual(prerequisites({"A": [], "B": ["A", "A"]})["B"], {"A"})

    def test_invalid(self):
        for bad in [[], {"": []}, {"A": "B"}, {"A": ["X"]}, {"A": [[]]}]:
            with self.assertRaises(ValueError):
                prerequisites(bad)

    def test_layers(self):
        self.assertEqual(terms(self.graph), [["A", "E"], ["B", "C"], ["D"]])

    def test_cycles(self):
        for bad in [{"A": ["A"]}, {"A": ["B"], "B": ["A"]}]:
            with self.assertRaisesRegex(ValueError, "Cycle"):
                terms(prerequisites(bad))

    def test_empty(self):
        self.assertEqual(terms({}), [])
        self.assertEqual(critical_path({}, []), [])

    def test_tie(self):
        self.assertEqual(critical_path(self.graph, terms(self.graph)), ["A", "B", "D"])

    def test_longer_branch(self):
        graph = prerequisites({"A": [], "B": ["A"], "C": ["A", "B"]})
        self.assertEqual(critical_path(graph, terms(graph)), ["A", "B", "C"])

    def test_diamond(self):
        self.assertEqual(affected(self.graph, "A"), {"B", "C", "D"})

    def test_leaf(self):
        self.assertEqual(affected(self.graph, "D"), set())

    def test_unknown(self):
        with self.assertRaises(ValueError):
            affected(self.graph, "X")

    def test_completed_courses_change_the_remaining_plan(self):
        graph = remaining_courses(self.graph, ["A", "B", "B"])
        schedule = terms(graph)
        self.assertEqual(schedule, [["C", "E"], ["D"]])
        self.assertEqual(critical_path(graph, schedule), ["C", "D"])
        self.assertEqual(affected(graph, "C"), {"D"})
        self.assertEqual(self.graph["D"], {"B", "C"})

    def test_every_course_complete(self):
        self.assertEqual(remaining_courses(self.graph, self.graph), {})

    def test_unknown_completed_course(self):
        with self.assertRaisesRegex(ValueError, "Unknown completed courses: X"):
            remaining_courses(self.graph, ["X"])

    def test_completed_course_without_its_prerequisite(self):
        with self.assertRaisesRegex(ValueError, "unlisted prerequisites: A"):
            remaining_courses(self.graph, ["B"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("catalog", nargs="?")
    parser.add_argument("--completed", action="append", default=[],
                        metavar="COURSE", help="Course already passed (repeatable)")
    parser.add_argument("--missing", help="Show courses affected by a missing prerequisite")
    parser.add_argument("--test", action="store_true")
    args = parser.parse_args()
    if args.test:
        unittest.main(argv=["solutions.py"])
    if not args.catalog:
        parser.error("Provide a JSON catalog or --test")
    try:
        with open(args.catalog, encoding="utf-8") as source:
            graph = prerequisites(json.load(source))
        schedule = terms(graph)
        if args.completed:
            graph = remaining_courses(graph, args.completed)
            schedule = terms(graph)
        if not schedule:
            print("No courses remaining.")
        for i, batch in enumerate(schedule, 1):
            print(f"Term {i}:", ", ".join(batch))
        print("Critical path:", " -> ".join(critical_path(graph, schedule)) or "none")
        if args.missing is not None:
            print("Blocked:", ", ".join(sorted(affected(graph, args.missing))) or "none")
    except (ValueError, OSError) as error:
        parser.error(str(error))
