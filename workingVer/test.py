import tkinter as tk
from tkinter import filedialog, ttk, scrolledtext
from displayTokenizer import d_tokenize_file
from parser import exec_program
from guiTransition import *
import sys
import io

class LolcodeGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("LOLCODE Interpreter GUI")

        self.create_widgets()

    def create_widgets(self):
        # Frames
        top_frame = tk.Frame(self.root)
        top_frame.pack(fill=tk.BOTH, expand=True)

        bottom_frame = tk.Frame(self.root)
        bottom_frame.pack(fill=tk.BOTH, expand=True)

        # Text areas
        self.code_text = scrolledtext.ScrolledText(top_frame, width=60, height=20)
        self.lexer_text = scrolledtext.ScrolledText(top_frame, width=40, height=20)
        # Header for lexers
        # self.lexer_text.insert("1.0", "===== LEXEMES | TYPE =====")(top_frame, width=40, height=20)
        self.code_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.lexer_text.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        self.symbol_table_text = scrolledtext.ScrolledText(bottom_frame, width=40, height=15)
        # Header for symbol table
        # self.symbol_table_text.insert("1.0", "===== SYMBOL TABLE =====")(bottom_frame, width=40, height=15)
        self.output_text = scrolledtext.ScrolledText(bottom_frame, width=60, height=15)
        self.symbol_table_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.output_text.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        # Buttons
        btn_frame = tk.Frame(self.root)
        btn_frame.pack(fill=tk.X)

        open_btn = tk.Button(btn_frame, text="Open .lol File", command=self.open_file)
        run_btn = tk.Button(btn_frame, text="Execute", command=self.run_code)

        open_btn.pack(side=tk.LEFT, padx=5, pady=5)
        run_btn.pack(side=tk.LEFT, padx=5, pady=5)

    def open_file(self):
        file_path = filedialog.askopenfilename(filetypes=[("LOLCODE Files", "*.lol")])
        if not file_path:
            return

        with open(file_path, "r", encoding="utf-8") as f:
            lines = f.read().splitlines()

        # Display code
        self.code_text.delete("1.0", tk.END)
        for line in lines:
            self.code_text.insert(tk.END, line + "\n")

        # Lex token display
        tokens = d_tokenize_file(lines)
        self.lexer_text.delete("1.0", tk.END)
        for t in tokens:
            self.lexer_text.insert(tk.END, f"{t['lexeme']:20} | {t['type']}\n")

    def run_code(self):
        import tkinter.simpledialog as sd
        import builtins
        
        # Patch input() for GIMMEH
        def gui_input(prompt=""):
            return sd.askstring("GIMMEH", prompt) or ""
        old_input = builtins.input
        builtins.input = gui_input(self)
        code = self.code_text.get("1.0", tk.END).splitlines()

        symtab = {}

        # Capture print output
        old_stdout = sys.stdout
        sys.stdout = mystdout = io.StringIO()

        try:
            exec_program(code, symtab)
        except Exception as e:
            print("ERROR:", e)

        sys.stdout = old_stdout

        # restore input()
        import builtins
        builtins.input = old_input

        # Display output terminal
        self.output_text.delete("1.0", tk.END)
        self.output_text.insert(tk.END, mystdout.getvalue())

        # Display symbol table
        self.symbol_table_text.delete("1.0", tk.END)
        for key, val in symtab.items():
            if key.startswith("_"):
                continue
            self.symbol_table_text.insert(tk.END, f"{key}: {val}\n")

if __name__ == "__main__":
    root = tk.Tk()
    app = LolcodeGUI(root)
    root.mainloop()
