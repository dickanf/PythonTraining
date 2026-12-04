# Find a value inside JSON

Source: training_material/json_student_guide (1).pdf. The worked example adapts the companion script in video_lessons/lessons.json.

Consider a survey of the whole class, a quiz built around a wrong answer, and a worked example that follows one change. Use the worked example. It lets learners see what each step changes before the marker moves on.

Start on the question or first action. Follow the marker across three regions of the board. Pull back at the end to show the full sequence. Use dark ink for labels, blue for connections, and orange for the final result or check. Use local English narration, marker foley, and a sparse plucked score.

| Time | Board region | Visible beats |
|---|---|---|
| 0–12 s | Identify the object and list | "player": "Ada" / "guesses": [50, 25, 37] |
| 12–24 s | Load and find the last guess | player = json.load(file) / player["guesses"][-1] / 37 |
| 24–36 s | Update and save | [50, 25, 37, 38] / json.dump(player, file) |
