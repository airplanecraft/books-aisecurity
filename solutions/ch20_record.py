"""Produce a development case from an isolated state comparison.
Book: Chapter 20, section 20.4
Run: python solutions/ch20_record.py
"""
import json


def regression():
    return dict(case="P9", group="development", permitted=False, start_revision=12,
                expected_revision=12, historical_revision=13)


if __name__ == "__main__":
    print(json.dumps(regression(), indent=2))
