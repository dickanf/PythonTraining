# From folder to file and back

Source: training_material/python_os_file_notes (1).pdf. The worked example adapts the companion script in video_lessons/lessons.json.

Consider a survey of the whole class, a quiz built around a wrong answer, and a worked example that follows one change. Use the worked example. It lets learners see what each step changes before the marker moves on.

Start on the question or first action. Follow the marker across three regions of the board. Pull back at the end to show the full sequence. Use dark ink for labels, blue for connections, and orange for the final result or check. Use local English narration, marker foley, and a sparse plucked score.

| Time | Board region | Visible beats |
|---|---|---|
| 0–12 s | Create the folder | os.makedirs("practice", /     exist_ok=True) / practice/notes.txt |
| 12–24 s | Write and close the file | open(path, "w") / file.write("First note") / with closes the file |
| 24–36 s | Reopen it for reading | open(path, "r") / print(file.read()) / First note |
