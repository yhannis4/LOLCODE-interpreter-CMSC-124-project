"""
CMSC 124 LOLCode Interpreter GUI
CENTENO | JAMISON | PRUDENCIO
"""

import tkinter as tk
from tkinter import filedialog, messagebox, simpledialog, scrolledtext
import re
import sys
import os
from datatype import *
from parser import exec_program, EvalError
from displayTokenizer import d_tokenize_file

class LOLCodeInterpreterGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("LOLCode Interpreter - CMSC 124")
        self.root.geometry("1200x800")
        
        # For storing user input when GIMMEH is encountered
        self.user_input_queue = []
        self.waiting_for_input = False
        
        # Create menu
        self.create_menu()
        
        # Create main frames
        self.create_widgets()
        
        # Initialize symbol table
        self.symtab = {"IT": make_noob()}
        
    def create_menu(self):
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)
        
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="File", menu=file_menu)
        file_menu.add_command(label="Open", command=self.open_file, accelerator="Ctrl+O")
        file_menu.add_command(label="Run", command=self.run_code, accelerator="F5")
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=self.root.quit)
        
        # Bind shortcuts
        self.root.bind('<Control-o>', lambda e: self.open_file())
        self.root.bind('<F5>', lambda e: self.run_code())
    
    def create_widgets(self):
        # Top frame for file info
        top_frame = tk.Frame(self.root, height=30)
        top_frame.pack(fill=tk.X, padx=5, pady=5)
        
        self.file_label = tk.Label(top_frame, text="No file loaded", anchor="w")
        self.file_label.pack(side=tk.LEFT, fill=tk.X, expand=True)
        
        # Main content area (2x2 grid)
        main_frame = tk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Row 1: Code editor and Lexemes
        row1_frame = tk.Frame(main_frame)
        row1_frame.pack(fill=tk.BOTH, expand=True)
        
        # Code editor (left)
        code_frame = tk.LabelFrame(row1_frame, text="LOLCode Source", padx=5, pady=5)
        code_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 5))
        
        self.code_text = scrolledtext.ScrolledText(code_frame, wrap=tk.WORD, font=("Consolas", 10))
        self.code_text.pack(fill=tk.BOTH, expand=True)
        
        # Lexemes display (right)
        lexeme_frame = tk.LabelFrame(row1_frame, text="Lexemes", padx=5, pady=5)
        lexeme_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        self.lexeme_text = scrolledtext.ScrolledText(lexeme_frame, wrap=tk.WORD, font=("Consolas", 10), state='disabled')
        self.lexeme_text.pack(fill=tk.BOTH, expand=True)
        
        # Row 2: Symbol table and Output
        row2_frame = tk.Frame(main_frame)
        row2_frame.pack(fill=tk.BOTH, expand=True, pady=(10, 0))
        
        # Symbol table (left)
        symtab_frame = tk.LabelFrame(row2_frame, text="Symbol Table", padx=5, pady=5)
        symtab_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 5))
        
        self.symtab_text = scrolledtext.ScrolledText(symtab_frame, wrap=tk.WORD, font=("Consolas", 10), state='disabled')
        self.symtab_text.pack(fill=tk.BOTH, expand=True)
        
        # Output console (right)
        output_frame = tk.LabelFrame(row2_frame, text="Output Console", padx=5, pady=5)
        output_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        self.output_text = scrolledtext.ScrolledText(output_frame, wrap=tk.WORD, font=("Consolas", 10), state='disabled')
        self.output_text.pack(fill=tk.BOTH, expand=True)
        
        # Bottom frame for buttons
        bottom_frame = tk.Frame(self.root)
        bottom_frame.pack(fill=tk.X, padx=5, pady=5)
        
        self.run_button = tk.Button(bottom_frame, text="Run (F5)", command=self.run_code, width=10)
        self.run_button.pack(side=tk.LEFT, padx=(0, 5))
        
        self.clear_button = tk.Button(bottom_frame, text="Clear All", command=self.clear_all, width=10)
        self.clear_button.pack(side=tk.LEFT)
        
        # Status bar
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
                
                # Clear previous outputs
                self.clear_outputs()
                
            except Exception as e:
                messagebox.showerror("Error", f"Could not open file: {e}")
    
    def clear_all(self):
        self.code_text.delete(1.0, tk.END)
        self.clear_outputs()
        self.file_label.config(text="No file loaded")
        self.symtab = {"IT": make_noob()}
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
        """Show input dialog when GIMMEH is encountered"""
        self.waiting_for_input = True
        self.root.after(100, lambda: self.root.focus_force())
        
        # Create a modal dialog
        dialog = tk.Toplevel(self.root)
        dialog.title("GIMMEH - User Input")
        dialog.geometry("400x150")
        dialog.transient(self.root)
        dialog.grab_set()
        
        # Center the dialog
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
            result.append("")  # Empty string if cancelled
            dialog.destroy()
        
        button_frame = tk.Frame(dialog)
        button_frame.pack(pady=10)
        
        tk.Button(button_frame, text="Submit", command=submit, width=10).pack(side=tk.LEFT, padx=5)
        tk.Button(button_frame, text="Cancel", command=cancel, width=10).pack(side=tk.LEFT, padx=5)
        
        dialog.bind('<Return>', lambda e: submit())
        dialog.bind('<Escape>', lambda e: cancel())
        
        # Wait for dialog to close
        self.root.wait_window(dialog)
        
        self.waiting_for_input = False
        return result[0] if result else ""
    
    def custom_input(self, prompt=""):
        """Custom input function that shows GUI dialog instead of console"""
        return self.get_user_input(prompt)
    
    def redirect_output(self, text):
        """Redirect print statements to output_text widget"""
        self.output_text.config(state='normal')
        self.output_text.insert(tk.END, text)
        self.output_text.see(tk.END)
        self.output_text.config(state='disabled')
        self.root.update_idletasks()
    
    def run_code(self):
        # Clear previous outputs
        self.clear_outputs()
        self.symtab = {"IT": make_noob()}
        
        # Get code from editor
        code = self.code_text.get(1.0, tk.END).strip()
        if not code:
            messagebox.showwarning("Warning", "No code to run!")
            return
        
        # Save to temp file for processing
        import tempfile
        with tempfile.NamedTemporaryFile(mode='w', suffix='.lol', delete=False) as tmp:
            tmp.write(code)
            tmp_path = tmp.name
        
        try:
            self.update_status("Running...")
            
            # Tokenize and display lexemes
            raw_lines = code.split('\n')
            tokens = d_tokenize_file(raw_lines)
            
            self.lexeme_text.config(state='normal')
            for tok in tokens:
                self.lexeme_text.insert(tk.END, f"{tok['lexeme']:20} | {tok['type']}\n")
            self.lexeme_text.config(state='disabled')
            
            # Redirect stdout to capture output
            import io
            old_stdout = sys.stdout
            old_stdin = sys.stdin
            
            # Create custom stdin that uses our GUI input
            class GUIStdin:
                def readline(self):
                    return self.custom_input() + "\n"
                
                def custom_input(self):
                    return self.parent.custom_input("Enter value for GIMMEH:")
                
                def __init__(self, parent):
                    self.parent = parent
            
            sys.stdin = GUIStdin(self)
            
            # Capture output
            output_capture = io.StringIO()
            sys.stdout = output_capture
            
            try:
                # Run the program
                program_lines = [line + '\n' for line in raw_lines]
                exec_program(program_lines, self.symtab)
                
                # Get captured output
                output = output_capture.getvalue()
                if output:
                    self.redirect_output(output)
                
            finally:
                # Restore stdout/stdin
                sys.stdout = old_stdout
                sys.stdin = old_stdin
            
            # Display symbol table
            self.symtab_text.config(state='normal')
            self.symtab_text.insert(tk.END, "Variable | Type | Value\n")
            self.symtab_text.insert(tk.END, "-" * 40 + "\n")
            for k, v in self.symtab.items():
                self.symtab_text.insert(tk.END, f"{k:8} | {v[0]:6} | {v[1]}\n")
            self.symtab_text.config(state='disabled')
            
            self.update_status("Execution completed successfully")
            
        except EvalError as e:
            self.redirect_output(f"Runtime error: {e}\n")
            self.update_status(f"Error: {e}")
        except Exception as e:
            self.redirect_output(f"Unexpected error: {e}\n")
            self.update_status(f"Unexpected error: {e}")
        finally:
            # Clean up temp file
            import os
            if os.path.exists(tmp_path):
                os.unlink(tmp_path)

def main():
    root = tk.Tk()
    app = LOLCodeInterpreterGUI(root)
    
    # Handle GIMMEH input by overriding input() globally
    import builtins
    original_input = builtins.input
    
    def custom_input(prompt=""):
        return app.custom_input(prompt)
    
    # This is tricky because we need to override input in the parser module
    # Better approach: Modify your parser to use a custom input function
    
    root.mainloop()

if __name__ == "__main__":
    main()