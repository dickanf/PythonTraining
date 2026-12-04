# Why Sam ranks first

Source: training_material/guessing-game-leaderboard.html. The worked example adapts the companion script in video_lessons/lessons.json.

Consider a survey of the whole class, a quiz built around a wrong answer, and a worked example that follows one change. Use the worked example. It lets learners see what each step changes before the marker moves on.

Start on the question or first action. Follow the marker across three regions of the board. Pull back at the end to show the full sequence. Use dark ink for labels, blue for connections, and orange for the final result or check. Use local English narration, marker foley, and a sparse plucked score.

| Time | Board region | Visible beats |
|---|---|---|
| 0–12 s | Compare the attempts | Ada   4 attempts / Sam   2 attempts |
| 12–24 s | Sort by attempts | key = itemgetter("attempts") / Sam   2 attempts / Ada   4 attempts |
| 24–36 s | Number the sorted rows | enumerate(ranked, start=1) / 1   Sam   2 / 2   Ada   4 |
