# Follow a button click in Tkinter

Source: training_material/Tkinter_GUI_Teaching_Handbook (1).pdf. The worked example adapts the companion script in video_lessons/lessons.json.

Consider a survey of the whole class, a quiz built around a wrong answer, and a worked example that follows one change. Use the worked example. It lets learners see what each step changes before the marker moves on.

Start on the question or first action. Follow the marker across three regions of the board. Pull back at the end to show the full sequence. Use dark ink for labels, blue for connections, and orange for the final result or check. Use local English narration, marker foley, and a sparse plucked score.

| Time | Board region | Visible beats |
|---|---|---|
| 0–12 s | Give the label a starting value | result = tk.Label(root, /     text="Ready") |
| 12–24 s | Connect a callback | command=say_hello / result.config(text="Hello!") |
| 24–36 s | Start the event loop | root.mainloop() / Click Say hello / Ready  >  Hello! |
