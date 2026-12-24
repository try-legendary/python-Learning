# Course Path

Course Path reads a JSON course catalog and shows the earliest term you could take each course, the longest prerequisite chain, and which courses a missing prerequisite would block. It runs offline with Python 3.9 or newer.

From this directory, try the sample catalog:

```sh
python3 solutions.py courses.json --completed "Intro to Python" --missing "Algorithms"
```

```text
Term 1: Data Structures, Discrete Math
Term 2: Algorithms
Term 3: Capstone
Critical path: Data Structures -> Algorithms -> Capstone
Blocked: Capstone
```

Use your own JSON file to plan a different catalog. Each key is a course name and each value lists the courses you must pass first. Repeat `--completed` for each course you've passed, including its prerequisites. `--missing` checks the downstream impact of a course you still need to take.

The planner assumes every course takes one term, every course is offered every term, and there are no credit or seat limits.

Run the tests with:

```sh
python3 solutions.py --test
```
