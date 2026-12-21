"""Exercism Python practice | 2026-12-21 | 53 tests passed.
https://github.com/exercism/python/tree/main/exercises/practice/hamming
https://github.com/exercism/python/tree/main/exercises/practice/isogram
https://github.com/exercism/python/tree/main/exercises/practice/pangram
https://github.com/exercism/python/tree/main/exercises/practice/raindrops
"""

from string import ascii_lowercase


def distance(first, second):
    if len(first) != len(second):
        raise ValueError("Strands must be of equal length.")
    return sum(a != b for a, b in zip(first, second))


def is_isogram(string):
    letters = [c for c in string.lower() if c.isalpha()]
    return len(letters) == len(set(letters))


def is_pangram(sentence):
    return set(ascii_lowercase).issubset(sentence.lower())


def convert(number):
    sounds = [(3, "Pling"), (5, "Plang"), (7, "Plong")]
    return "".join(sound for factor, sound in sounds if number % factor == 0) or str(number)
