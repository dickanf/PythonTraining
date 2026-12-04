# Measure the time between two readings

Source: training_material/python_time_beginner_notes (1).pdf. The worked example adapts the companion script in video_lessons/lessons.json.

Consider a survey of the whole class, a quiz built around a wrong answer, and a worked example that follows one change. Use the worked example. It lets learners see what each step changes before the marker moves on.

Start on the question or first action. Follow the marker across three regions of the board. Pull back at the end to show the full sequence. Use dark ink for labels, blue for connections, and orange for the final result or check. Use local English narration, marker foley, and a sparse plucked score.

| Time | Board region | Visible beats |
|---|---|---|
| 0–12 s | Read the start | start = time.perf_counter() / Start |
| 12–24 s | Wait, then read again | time.sleep(0.5) / end = time.perf_counter() |
| 24–36 s | Subtract the readings | elapsed = end - start / About 0.5 seconds |
