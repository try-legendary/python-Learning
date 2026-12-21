#!/bin/sh
set -eu
cd "$(dirname "$0")"
mkdir -p build/classes build/tests
javac --release 17 -encoding UTF-8 -d build/classes src/App.java src/Planner.java
javac --release 17 -encoding UTF-8 -cp build/classes -d build/tests test/PlannerTest.java
java -cp build/classes:build/tests PlannerTest
jar --create --file PothBondhu.jar --main-class App -C build/classes . -C web .
