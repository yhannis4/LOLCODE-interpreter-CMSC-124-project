

from tkinter import *
from tkinter import filedialog as fd


root = Tk()

ctrl = Frame()
ctrl.pack(side="top", fill="x", padx=6, pady=6)

# Button(ctrl, text="Run", command=.on_run).pack(side="left")
# Button(ctrl, text="Load", command=.on_load).pack(side="left", padx=(6,0))
# Button(ctrl, text="Save", command=.on_save).pack(side="left", padx=(6,0))
# Button(ctrl, text="Clear Output", command=.clear_output).pack(side="left", padx=(6,0))

main_pane = PanedWindow(ctrl, orient="horizontal")
main_pane.pack(fill="both", expand=True, padx=6, pady=(0,6))

# -----------------------------------------------------------
# LEFT PANE (vertical split: editor on top, output bottom)
# -----------------------------------------------------------
left_pane = PanedWindow(main_pane, orient="vertical")
main_pane.add(left_pane)

# ---------------- Editor Frame ----------------
editor_frame = Frame(left_pane)
Label(editor_frame, text="LOLCODE Editor").pack(side="top", anchor="w", padx=4, pady=(0,2))

editor_box = Frame(editor_frame)
editor_box.pack(fill="both", expand=True)

editor = Text(editor_box, wrap="none", font=("Consolas", 11))
editor.pack(side="left", fill="both", expand=True)

ed_scroll_y = Scrollbar(editor_box, orient=VERTICAL, command=editor.yview)
ed_scroll_y.pack(side="left", fill="y")

ed_scroll_x = Scrollbar(editor_frame, orient=HORIZONTAL, command=editor.xview)
ed_scroll_x.pack(side="bottom", fill="x")

editor.configure(yscrollcommand=ed_scroll_y.set, xscrollcommand=ed_scroll_x.set)

left_pane.add(editor_frame)   # Editor gets 60%

# ---------------- Output Frame ----------------
output_frame = Frame(left_pane)
Label(output_frame, text="Output").pack(side="top", anchor="w")

out_box = Frame(output_frame)
out_box.pack(fill="both", expand=True)

output = Text(out_box, height=12, wrap="none",
                    font=("Consolas", 10), state="disabled")
output.pack(side="left", fill="both", expand=True)

out_scroll = Scrollbar(out_box, orient=VERTICAL, command=output.yview)
out_scroll.pack(side="left", fill="y")
output.configure(yscrollcommand=out_scroll.set)

left_pane.add(output_frame)   # Output gets ~40%

# -----------------------------------------------------------
# RIGHT PANE (vertical: symbol table on top, AST below)
# -----------------------------------------------------------
right_pane = PanedWindow(main_pane, orient="vertical")
main_pane.add(right_pane)