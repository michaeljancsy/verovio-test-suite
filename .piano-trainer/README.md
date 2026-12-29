# Piano Trainer's own tests

This branch follows `main` and adds tests for the changes in Piano Trainer's
copy of [Verovio](https://github.com/michaeljancsy/verovio) (branch `app-6.4.1`).

- `_piano-trainer/`: one small score for each mistake that a change corrects. Tests that are also
  offered to Verovio's authors are in the normal folders instead: `_musicxml/023`, `_musicxml/024`,
  `rest/rest-024` and `rest/rest-025`.
- `.piano-trainer/check.py`: draws the whole test suite and compares it with
  `.piano-trainer/expected.json`, the result of the version the app uses.

After a change in our Verovio, run the check. Only the files that the change is meant for may
differ. Look at their drawings, add a new score for the change, and record the new result:

    python3 .piano-trainer/check.py path/to/verovio path/to/verovio-source/data
    python3 .piano-trainer/check.py path/to/verovio path/to/verovio-source/data --record

Build the command-line program first, from a copy of our Verovio (about 5 to 10 minutes):

    cmake -S path/to/verovio-source/cmake -B build -DCMAKE_BUILD_TYPE=Release
    cmake --build build --parallel 4

The record depends on the platform. It was made on Linux (x86) with a release build. On a Mac, about
130 drawings differ from it with every version, probably from rounding. So on a Mac, record the
version before the change first, then compare, and don't commit that record.

`font-002` can't be drawn by the command-line program and
is recorded as failed.
