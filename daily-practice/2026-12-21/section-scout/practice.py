"""Three original campus scheduling exercises. Run with python practice.py.
Times are minutes from midnight. Each interval includes its start and excludes its end.
"""
import unittest


def ordered(classes):
    slots = sorted(classes)
    if any(not 0 <= start < end <= 1440 for start, end in slots):
        raise ValueError("Invalid class time")
    return slots


def waiting_time(classes):
    """1. Sum gaps in a day, rejecting clashes. O(n log n) time."""
    total = 0
    previous = None
    for start, end in ordered(classes):
        if previous is not None:
            if start < previous:
                raise ValueError("Classes overlap")
            total += start - previous
        previous = end
    return total


def rooms_needed(classes):
    """2. Find peak simultaneous room demand. End events win ties. O(n log n)."""
    events = []
    for start, end in ordered(classes):
        events.extend([(start, 1), (end, -1)])
    active = peak = 0
    for _, change in sorted(events):
        active += change
        peak = max(active, peak)
    return peak


def most_workshops(classes):
    """3. Attend as many workshops as possible. O(n log n).

    Taking the earliest finish leaves at least as much time as any other
    first choice, so exchanging it into an optimal schedule preserves the count.
    """
    chosen = []
    for start, end in sorted(ordered(classes), key=lambda slot: slot[1]):
        if not chosen or start >= chosen[-1][1]:
            chosen.append((start, end))
    return chosen


class Tests(unittest.TestCase):
    def test_gap(self):
        self.assertEqual(waiting_time([(750, 840), (540, 630), (630, 720)]), 30)

    def test_clash(self):
        with self.assertRaises(ValueError):
            waiting_time([(10, 40), (20, 30)])

    def test_empty(self):
        self.assertEqual(waiting_time([]), 0)
        self.assertEqual(rooms_needed([]), 0)
        self.assertEqual(most_workshops([]), [])

    def test_reuse(self):
        self.assertEqual(rooms_needed([(0, 30), (30, 60)]), 1)

    def test_peak(self):
        self.assertEqual(rooms_needed([(0, 30), (0, 30), (10, 15)]), 3)

    def test_workshops(self):
        self.assertEqual(most_workshops([(0, 90), (10, 20), (20, 30)]),
                         [(10, 20), (20, 30)])

    def test_bad_time(self):
        for solve in (waiting_time, rooms_needed, most_workshops):
            with self.assertRaises(ValueError):
                solve([(40, 40)])


if __name__ == "__main__":
    unittest.main()
