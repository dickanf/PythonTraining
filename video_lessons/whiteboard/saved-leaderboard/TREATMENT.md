# How a score survives a restart

Source: training_material/saved-guessing-game-leaderboard.html. The worked example adapts the companion script in video_lessons/lessons.json.

Consider a survey of the whole class, a quiz built around a wrong answer, and a worked example that follows one change. Use the worked example. It lets learners see what each step changes before the marker moves on.

Start on the question or first action. Follow the marker across three regions of the board. Pull back at the end to show the full sequence. Use dark ink for labels, blue for connections, and orange for the final result or check. Use local English narration, marker foley, and a sparse plucked score.

| Time | Board region | Visible beats |
|---|---|---|
| 0–12 s | Load the existing scores | leaderboard.json / Sam   2 attempts / Lee   5 attempts |
| 12–24 s | Add and rank one score | Ada   3 attempts / Sam 2   Ada 3   Lee 5 |
| 24–36 s | Save the updated list | json.dump(scores, file) / Close and reopen / Sam 2   Ada 3   Lee 5 |
