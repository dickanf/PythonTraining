# Python Programming 123

A static training hub with nine PDF guides, a starter worksheet, and the interactive Python Dry Run Lab.

Open `index.html` to browse the training materials. The lab is available at `dry-run/index.html`.

The GitHub Pages site publishes from the root of `main`.

## Biweekly lesson preparation

The first follow-up lesson extends the guessing game with a leaderboard using
`operator.itemgetter`. Find it under **Class lessons** on the homepage.

Run the lesson automation from a local scheduler, once daily with overlapping
runs disabled. Choose the date of the first class to automate. The runner
prepares one lesson for the current 14-day interval starting on that date.
It skips intervals already linked from the homepage.

```powershell
python lesson_automation.py --first-class YYYY-MM-DD -- path-to-local-agent
```

Supply an offline agent executable that reads one JSON request from standard
input and writes its response to standard output. Each request contains a
`role`, an `instruction`, and a `context`. The planner returns text, the
writer returns a JSON draft, and the reviewer returns `APPROVED` or feedback.
A successful run adds the worksheet and links it from the local homepage.

Run the checks with `python -B -m unittest -v`.
