"""
CMSC 124 LOLCode Interpreter GUI
CENTENO | JAMISON | PRUDENCIO
"""

import tkinter as tk
from tkinter import filedialog, messagebox, simpledialog, scrolledtext
import re
import sys
import os
import io
from datatype import *
from parser import exec_program, EvalError, FunctionReturn, SwitchBreak
from displayTokenizer import d_tokenize_file
import builtins

class LOLCodeInterpreterGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("LOLCode Interpreter - CMSC 124")
        self.root.geometry("1200x800")
        self.original_input = builtins.input
        self.create_menu()
        self.create_widgets()
        
    def create_menu(self):
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)
        
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="File", menu=file_menu)
        file_menu.add_command(label="Open", command=self.open_file, accelerator="Ctrl+O")
        file_menu.add_command(label="Run", command=self.run_code, accelerator="F5")
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=self.root.quit)
        
        self.root.bind('<Control-o>', lambda e: self.open_file())
        self.root.bind('<F5>', lambda e: self.run_code())
    
    def create_widgets(self):
        top_frame = tk.Frame(self.root, height=30)
        top_frame.pack(fill=tk.X, padx=5, pady=5)
        
        self.file_label = tk.Label(top_frame, text="No file loaded", anchor="w")
        self.file_label.pack(side=tk.LEFT, fill=tk.X, expand=True)
        
        main_frame = tk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        row1_frame = tk.Frame(main_frame)
        row1_frame.pack(fill=tk.BOTH, expand=True)
        
        code_frame = tk.LabelFrame(row1_frame, text="LOLCode Source", padx=5, pady=5)
        code_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 5))
        
        self.code_text = scrolledtext.ScrolledText(code_frame, wrap=tk.WORD, font=("Consolas", 10))
        self.code_text.pack(fill=tk.BOTH, expand=True)
        
        lexeme_frame = tk.LabelFrame(row1_frame, text="Lexemes", padx=5, pady=5)
        lexeme_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        self.lexeme_text = scrolledtext.ScrolledText(lexeme_frame, wrap=tk.WORD, font=("Consolas", 10), state='disabled')
        self.lexeme_text.pack(fill=tk.BOTH, expand=True)
        
        row2_frame = tk.Frame(main_frame)
        row2_frame.pack(fill=tk.BOTH, expand=True, pady=(10, 0))
        
        symtab_frame = tk.LabelFrame(row2_frame, text="Symbol Table", padx=5, pady=5)
        symtab_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 5))
        
        self.symtab_text = scrolledtext.ScrolledText(symtab_frame, wrap=tk.WORD, font=("Consolas", 10), state='disabled')
        self.symtab_text.pack(fill=tk.BOTH, expand=True)
        
        output_frame = tk.LabelFrame(row2_frame, text="Output Console", padx=5, pady=5)
        output_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        self.output_text = scrolledtext.ScrolledText(output_frame, wrap=tk.WORD, font=("Consolas", 10), state='disabled')
        self.output_text.pack(fill=tk.BOTH, expand=True)
        
        bottom_frame = tk.Frame(self.root)
        bottom_frame.pack(fill=tk.X, padx=5, pady=5)
        
        self.run_button = tk.Button(bottom_frame, text="Run (F5)", command=self.run_code, width=10)
        self.run_button.pack(side=tk.LEFT, padx=(0, 5))
        
        self.clear_button = tk.Button(bottom_frame, text="Clear All", command=self.clear_all, width=10)
        self.clear_button.pack(side=tk.LEFT)
        
        self.status_bar = tk.Label(self.root, text="Ready", bd=1, relief=tk.SUNKEN, anchor=tk.W)
        self.status_bar.pack(side=tk.BOTTOM, fill=tk.X)
    
    def open_file(self):
        filename = filedialog.askopenfilename(
            title="Select LOLCode file",
            filetypes=[("LOLCode files", "*.lol"), ("All files", "*.*")]
        )
        
        if filename:
            try:
                with open(filename, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                self.code_text.delete(1.0, tk.END)
                self.code_text.insert(1.0, content)
                self.file_label.config(text=f"File: {os.path.basename(filename)}")
                self.update_status(f"Loaded: {filename}")
                self.clear_outputs()
                
            except Exception as e:
                messagebox.showerror("Error", f"Could not open file: {e}")
    
    def clear_all(self):
        self.code_text.delete(1.0, tk.END)
        self.clear_outputs()
        self.file_label.config(text="No file loaded")
        self.update_status("Cleared all")
    
    def clear_outputs(self):
        for widget in [self.lexeme_text, self.symtab_text, self.output_text]:
            widget.config(state='normal')
            widget.delete(1.0, tk.END)
            widget.config(state='disabled')
    
    def update_status(self, message):
        self.status_bar.config(text=message)
        self.root.update_idletasks()
    
    def get_user_input(self, prompt="GIMMEH: Enter value"):
        dialog = tk.Toplevel(self.root)
        dialog.title("GIMMEH - User Input")
        dialog.geometry("400x150")
        dialog.transient(self.root)
        dialog.grab_set()
        
        dialog.update_idletasks()
        x = self.root.winfo_x() + (self.root.winfo_width() // 2) - (dialog.winfo_width() // 2)
        y = self.root.winfo_y() + (self.root.winfo_height() // 2) - (dialog.winfo_height() // 2)
        dialog.geometry(f"+{x}+{y}")
        
        tk.Label(dialog, text=prompt, font=("Arial", 10)).pack(pady=10)
        
        input_var = tk.StringVar()
        entry = tk.Entry(dialog, textvariable=input_var, font=("Arial", 10), width=40)
        entry.pack(pady=5)
        entry.focus_set()
        
        result = []
        
        def submit():
            result.append(input_var.get())
            dialog.destroy()
        
        def cancel():
            result.append("")
            dialog.destroy()
        
        button_frame = tk.Frame(dialog)
        button_frame.pack(pady=10)
        
        tk.Button(button_frame, text="Submit", command=submit, width=10).pack(side=tk.LEFT, padx=5)
        tk.Button(button_frame, text="Cancel", command=cancel, width=10).pack(side=tk.LEFT, padx=5)
        
        dialog.bind('<Return>', lambda e: submit())
        dialog.bind('<Escape>', lambda e: cancel())
        
        self.root.wait_window(dialog)
        
        return result[0] if result else ""
    
    def custom_input(self, prompt=""):
        return self.get_user_input(prompt)
    
    def redirect_output(self, text):
        self.output_text.config(state='normal')
        self.output_text.insert(tk.END, text)
        self.output_text.see(tk.END)
        self.output_text.config(state='disabled')
        self.root.update_idletasks()
    
    def run_code(self):
        self.clear_outputs()
        code = self.code_text.get(1.0, tk.END).strip()
        if not code:
            messagebox.showwarning("Warning", "No code to run!")
            return
        
        try:
            self.update_status("Running...")
            raw_lines = code.split('\n')
            tokens = d_tokenize_file(raw_lines)
            
            self.lexeme_text.config(state='normal')
            self.lexeme_text.insert(tk.END, "Lexeme            | Type\n")
            self.lexeme_text.insert(tk.END, "-" * 40 + "\n")
            for tok in tokens:
                lexeme = tok['lexeme']
                if len(lexeme) > 30:
                    lexeme = lexeme[:27] + "..."
                self.lexeme_text.insert(tk.END, f"{lexeme:18} | {tok['type']}\n")
            self.lexeme_text.config(state='disabled')
            
            program_lines = [line + '\n' for line in raw_lines]
            symtab = {"IT": make_noob()}
            output_capture = io.StringIO()
            original_print = __builtins__.print
            
            def gui_print(*args, **kwargs):
                output_capture.write(' '.join(str(arg) for arg in args))
                if 'end' not in kwargs or kwargs['end'] == '\n':
                    output_capture.write('\n')
                self.redirect_output(' '.join(str(arg) for arg in args))
                if 'end' not in kwargs or kwargs['end'] == '\n':
                    self.redirect_output('\n')
            
            __builtins__.print = gui_print
            builtins.input = self.custom_input
            
            try:
                exec_program(program_lines, symtab)
                output = output_capture.getvalue()
                if output:
                    self.redirect_output(output)
                self.update_symbol_table(symtab)
                self.update_status("Execution completed successfully")
                
            except EvalError as e:
                output = output_capture.getvalue()
                if output:
                    self.redirect_output(output)
                self.redirect_output(f"\nRuntime error: {e}\n")
                self.update_status(f"Error: {e}")
                self.update_symbol_table(symtab)
                
            except FunctionReturn as fr:
                output = output_capture.getvalue()
                if output:
                    self.redirect_output(output)
                if "IT" in symtab:
                    symtab["IT"] = fr.value
                self.update_symbol_table(symtab)
                self.update_status("Function returned successfully")
                
            except SwitchBreak:
                output = output_capture.getvalue()
                if output:
                    self.redirect_output(output)
                self.update_symbol_table(symtab)
                self.update_status("Switch break executed")
                
            except Exception as e:
                output = output_capture.getvalue()
                if output:
                    self.redirect_output(output)
                self.redirect_output(f"\nUnexpected error: {type(e).__name__}: {e}\n")
                self.update_status(f"Unexpected error: {e}")
                self.update_symbol_table(symtab)
                
            finally:
                __builtins__.print = original_print
                builtins.input = self.original_input
                
        except Exception as e:
            self.redirect_output(f"Setup error: {e}\n")
            self.update_status(f"Setup error: {e}")
    
    def update_symbol_table(self, symtab):
        self.symtab_text.config(state='normal')
        self.symtab_text.delete(1.0, tk.END)
        
        if not symtab:
            self.symtab_text.insert(tk.END, "No variables defined\n")
        else:
            self.symtab_text.insert(tk.END, "Variable  | Type    | Value\n")
            self.symtab_text.insert(tk.END, "-" * 40 + "\n")
            
            for key in sorted(symtab.keys()):
                value = symtab[key]
                if value is None:
                    continue
                    
                vtype, val = value
                
                if vtype == "YARN":
                    display_val = f'"{val}"'
                elif vtype == "TROOF":
                    display_val = "WIN" if val else "FAIL"
                elif vtype == "NOOB":
                    display_val = "NOOB"
                else:
                    display_val = str(val)
                
                self.symtab_text.insert(tk.END, f"{key:9} | {vtype:7} | {display_val}\n")
        
        self.symtab_text.config(state='disabled')
        self.root.update_idletasks()

def main():
    root = tk.Tk()
    app = LOLCodeInterpreterGUI(root)
    root.mainloop()

if __name__ == "__main__":
    main()
