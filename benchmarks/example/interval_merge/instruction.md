The Python project in `/app` calculates how long a meeting room was booked.
It gives the wrong answer when one booking sits entirely inside another. For example,

    python3 report.py 60-180 90-120

should print `120`, but it prints less than that.

Find the bug and fix it in place. Keep the existing function names and behaviour otherwise.
