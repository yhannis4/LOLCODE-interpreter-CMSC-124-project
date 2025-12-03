import io
import sys
import traceback
import tkinter as tk
from tkinter import ttk, filedialog, messagebox

# Our own modules
from LAnalyzerTokenNLexer import Lexer
from LParser import Parser, ParserError
from LEvaluator import Evaluator, SymbolTable, EvalError
from LNodes import *   # AST node classes, separated to add more if we can

# Build AST, converts the tokens into a label (what kind of node)
def ast_node_label(node):
    """Return compact label for a node (Style A)."""
    if node is None:
        return "None"
    t = type(node).__name__
    if isinstance(node, BinOpNode):
        return f"{t} ({node.op_token.value})"
    if isinstance(node, SmooshNode):
        return f"{t} ({node.op_token.value})"
    if isinstance(node, VisibleNode):
        return f"{t}"
    if isinstance(node, DeclarationNode):
        return f"{t} ({node.identifier_tok.value})"
    if isinstance(node, AssignmentNode):
        return f"{t} ({node.identifier_tok.value})"
    if isinstance(node, GimmehNode):
        return f"{t} ({node.identifier_tok.value})"
    if isinstance(node, IdentifierNode):
        return f"Identifier ({node.token.value})"
    if isinstance(node, NumberNode):
        return f"Number ({node.token.value})"
    if isinstance(node, YarnNode):
        # show yarn trimmed quotes
        v = node.token.value
        return f"Yarn ({v})"
    if isinstance(node, TroofNode):
        return f"Troof ({node.token.value})"
    if isinstance(node, ProgramStartNode):
        ver = getattr(node.version_tok, "value", None)
        return f"ProgramStart (version={ver})"
    if isinstance(node, ProgramEndNode):
        return "ProgramEnd"
    if isinstance(node, WazzupNode):
        return "WazzupBlock"
    return t

def build_ast_tree(tree, parent, node):
    """Recursively insert AST nodes into a ttk.Treeview."""
    if node is None:
        tree.insert(parent, "end", text="None")
        return
    label = ast_node_label(node)
    nid = tree.insert(parent, "end", text=label)

    # handle node-specific children
    if isinstance(node, ProgramStartNode) or isinstance(node, ProgramEndNode):
        return

    if isinstance(node, VisibleNode):
        build_ast_tree(tree, nid, node.expr_node)
        return

    if isinstance(node, DeclarationNode):
        if node.init_expr:
            build_ast_tree(tree, nid, node.init_expr)
        return

    if isinstance(node, AssignmentNode):
        build_ast_tree(tree, nid, node.value_expr)
        return

    if isinstance(node, GimmehNode):
        return

    if isinstance(node, BinOpNode):
        # left
        if node.left_node is not None:
            left_id = tree.insert(nid, "end", text="Left")
            build_ast_tree(tree, left_id, node.left_node)
        # an token (if present)
        if node.an_token:
            tree.insert(nid, "end", text=f"AN ({node.an_token.value})")
        # right
        right_id = tree.insert(nid, "end", text="Right")
        build_ast_tree(tree, right_id, node.right_node)
        return

    if isinstance(node, SmooshNode):
        for idx, opnd in enumerate(node.operands, start=1):
            child_id = tree.insert(nid, "end", text=f"Operand {idx}")
            build_ast_tree(tree, child_id, opnd)
        return

    # leaf nodes are already labelled, no need to dig deeper
    return




# GUI
class LInterpreterGUI(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("LOLCODE Interpreter — GUI")
        self.geometry("1200x760")
        self.create_widgets()

    def create_widgets(self):
        # Top control bar with buttons
        ctrl = ttk.Frame(self)
        ctrl.pack(side="top", fill="x", padx=6, pady=6)

        ttk.Button(ctrl, text="Run", command=self.on_run).pack(side="left")
        ttk.Button(ctrl, text="Load", command=self.on_load).pack(side="left", padx=(6,0))
        ttk.Button(ctrl, text="Save", command=self.on_save).pack(side="left", padx=(6,0))
        ttk.Button(ctrl, text="Clear Output", command=self.clear_output).pack(side="left", padx=(6,0))


        # Main horizontal plane, left is the text editor, then right are the AST and symbol table
        main_pane = ttk.Panedwindow(self, orient="horizontal")
        main_pane.pack(fill="both", expand=True, padx=6, pady=(0,6))

        # Left pane at the bottom for the outputs (it's split vertically)
        left_pane = ttk.Panedwindow(main_pane, orient="vertical")
        main_pane.add(left_pane, weight=3)

        # TEst Editor in the left panel
        editor_frame = ttk.Frame(left_pane)
        ttk.Label(editor_frame, text="LOLCODE Editor").pack(side="top", anchor="w", padx=4, pady=(0,2))

        editor_box = ttk.Frame(editor_frame)
        editor_box.pack(fill="both", expand=True)

        self.editor = tk.Text(editor_box, wrap="none", font=("Consolas", 11))
        self.editor.pack(side="left", fill="both", expand=True)

        ed_scroll_y = ttk.Scrollbar(editor_box, orient=tk.VERTICAL, command=self.editor.yview)
        ed_scroll_y.pack(side="left", fill="y")

        ed_scroll_x = ttk.Scrollbar(editor_frame, orient=tk.HORIZONTAL, command=self.editor.xview)
        ed_scroll_x.pack(side="bottom", fill="x")

        self.editor.configure(yscrollcommand=ed_scroll_y.set, xscrollcommand=ed_scroll_x.set)

        left_pane.add(editor_frame, weight=3)   # size of pane to be shared with output pane

        # Outpute frame
        output_frame = ttk.Frame(left_pane)
        ttk.Label(output_frame, text="Output").pack(side="top", anchor="w")

        out_box = ttk.Frame(output_frame)
        out_box.pack(fill="both", expand=True)

        self.output = tk.Text(out_box, height=12, wrap="none",
                            font=("Consolas", 10), state="disabled")
        self.output.pack(side="left", fill="both", expand=True)

        out_scroll = ttk.Scrollbar(out_box, orient=tk.VERTICAL, command=self.output.yview)
        out_scroll.pack(side="left", fill="y")
        self.output.configure(yscrollcommand=out_scroll.set)

        left_pane.add(output_frame, weight=2)   # Output gets ~40%


        #Right side, Symbol Table(Top) and AST(Bottom)
        right_pane = ttk.Panedwindow(main_pane, orient="vertical")
        main_pane.add(right_pane, weight=2)

        # Symbol Table
        sym_frame = ttk.Frame(right_pane)
        ttk.Label(sym_frame, text="Symbol Table").pack(side="top", anchor="w", padx=4, pady=(0,2))

        self.sym_tree = ttk.Treeview(sym_frame, columns=("type","value"),
                                    show="tree headings", height=10)
        self.sym_tree.heading("#0", text="Name")
        self.sym_tree.heading("type", text="Type")
        self.sym_tree.heading("value", text="Value")
        self.sym_tree.column("#0", width=110, anchor="w")
        self.sym_tree.column("type", width=90, anchor="center")
        self.sym_tree.column("value", width=170, anchor="w")
        self.sym_tree.pack(side="left", fill="both", expand=True)

        sym_scroll = ttk.Scrollbar(sym_frame, orient=tk.VERTICAL, command=self.sym_tree.yview)
        sym_scroll.pack(side="left", fill="y")
        self.sym_tree.configure(yscrollcommand=sym_scroll.set)

        right_pane.add(sym_frame, weight=1)

        # AST Viewer
        ast_frame = ttk.Frame(right_pane)
        ttk.Label(ast_frame, text="AST (Tree View)").pack(side="top", anchor="w", padx=4, pady=(0,2))

        ast_box = ttk.Frame(ast_frame)
        ast_box.pack(fill="both", expand=True)

        self.ast_tree = ttk.Treeview(ast_box)
        self.ast_tree.pack(side="left", fill="both", expand=True)

        ast_scroll = ttk.Scrollbar(ast_box, orient=tk.VERTICAL, command=self.ast_tree.yview)
        ast_scroll.pack(side="left", fill="y")
        self.ast_tree.configure(yscrollcommand=ast_scroll.set)

        right_pane.add(ast_frame, weight=2)

        self.update_idletasks()

    # Button Actions
    def on_load(self):
        p = filedialog.askopenfilename(filetypes=[("LOLCODE files","*.lol;*.txt"),("All files","*.*")])
        if not p:
            return
        try:
            with open(p, "r", encoding="utf-8") as f:
                code = f.read()
        except Exception as e:
            messagebox.showerror("Error", f"Cannot open file: {e}")
            return
        self.editor.delete("1.0", "end")
        self.editor.insert("1.0", code)

    def on_save(self):
        p = filedialog.asksaveasfilename(defaultextension=".lol", filetypes=[("LOLCODE files","*.lol"),("Text files","*.txt"),("All files","*.*")])
        if not p:
            return
        try:
            with open(p, "w", encoding="utf-8") as f:
                f.write(self.editor.get("1.0","end"))
        except Exception as e:
            messagebox.showerror("Error", f"Cannot save file: {e}")

    def clear_output(self):
        self.output.configure(state="normal")
        self.output.delete("1.0", "end")
        self.output.configure(state="disabled")

    def append_output(self, text):
        self.output.configure(state="normal")
        self.output.insert("end", str(text))
        self.output.see("end")
        self.output.configure(state="disabled")

    # cleans up the previous run, then calls evaluate_AST to read& process the program
    def on_run(self):
        code = self.editor.get("1.0", "end")
        # clear previous UI displays (but keep editor)
        self.clear_output()
        self.ast_tree.delete(*self.ast_tree.get_children())
        self.sym_tree.delete(*self.sym_tree.get_children())
        try:
            self.evaluate_AST(code)
        except Exception:
            self.append_output("Unhandled error during run:\n" + traceback.format_exc())

    # parse all into AST list, then evaluate
    def evaluate_AST(self, code_text):
        """
        Build units (single-line or multi-line blocks), parse each into an AST,
        show a combined AST tree for the whole program, then evaluate sequentially.
        """
        # prepare lines and remove block comments OBTW ... TLDR, strip them
        raw_lines = code_text.splitlines()
        lines = []
        skip = False
        for ln in raw_lines:
            up = ln.strip().upper()
            if up.startswith("OBTW"):
                skip = True
                continue
            if skip:
                if up.startswith("TLDR"):
                    skip = False
                continue
            clean = ln.strip()

            # Remove single-line comment starting with BTW
            if clean.upper().startswith("BTW"):
                continue
            # cut inline comments: x R 5  BTW comment
            if "BTW" in clean.upper():
                clean = clean[:clean.upper().index("BTW")].rstrip()

            lines.append(clean)



        # Helper functions to detect block starts/ends (same as shell) 
        # D pa naiimplement lahat, but need na nating irpocess at this stage, so with these markers
        # marereceive as single line ung block sana 

        #Implemented: OBTW & WAZZUP
        def starts_block(line):
            up = line.strip().upper()

            if up == "O RLY?": 
                return "IF"

            if up == "WTF?":
                return "SWITCH"

            if up.startswith("HOW DUZ I"):
                return "FUNC"

            if up.startswith("IM IN YR"):
                return "LOOP"

            if up == "WAZZUP":
                return "WAZZUP"

            return None


        def ends_block(line, block_type, loop_name=None):
            up = line.strip().upper()

            if block_type == "IF" and up == "OIC":
                return True

            if block_type == "SWITCH" and up == "OIC":
                return True

            if block_type == "FUNC" and up == "IF U SAY SO":
                return True

            if block_type == "WAZZUP" and up == "BUHBYE":
                return True

            if block_type == "LOOP":
                if loop_name and up == f"IM OUTTA YR {loop_name}".upper():
                    return True

            return False


        # First pass: group lines into units (single-line or multi-line blocks)
        units = []
        block_mode = False
        block_type = None
        block_buffer = []
        loop_name = None

        for idx, line in enumerate(lines, start=1):
            if not line.strip():
                continue
            if block_mode:
                block_buffer.append(line)
                if ends_block(line, block_type, loop_name):
                    print(f"[DBG] RAW BLOCK LINE: '{line}' → '{line.strip().upper()}'")
                    units.append(("\n".join(block_buffer), idx - len(block_buffer) + 1))
                    block_mode = False
                    block_type = None
                    block_buffer = []
                    loop_name = None
                continue
            bt = starts_block(line)
            if bt:
                block_mode = True
                block_type = bt
                block_buffer = [line]
                if bt == "LOOP":
                    parts = line.strip().split()
                    loop_name = parts[3] if len(parts) >= 4 else None
                continue
            # single line
            units.append((line, idx))

        # Prepare runtime data structures
        symbol_table = SymbolTable()
        evaluator = Evaluator(symbol_table)

        # Connect popup to evaluator
        evaluator.input_callback = self.popup_input


        # Second pass: parse each unit into ASTs (collect failures but continue)
        asts = []
        parse_errors = []
        for unit_text, lineno in units:
            try:
                # Handle multi-line blocks by lexing each line and combining tokens
                unit_lines = unit_text.split('\n')
                all_tokens = []
                for line in unit_lines:
                    lexer = Lexer(line, lineNum=lineno)
                    tokens = lexer.createTokens()
                    all_tokens.extend(tokens)
            except Exception as e:
                parse_errors.append((lineno, f"Lexing error: {e}"))
                asts.append(None)
                continue
            try:
                parser = Parser(all_tokens, symbol_table)
                ast = parser.parse()
                asts.append(ast)
            except ParserError as pe:
                parse_errors.append((lineno, f"Parser error: {pe}"))
                asts.append(None)
            except Exception as e:
                parse_errors.append((lineno, f"Unexpected parser error: {traceback.format_exc()}"))
                asts.append(None)

        # Display combined AST tree for the whole program
        self.ast_tree.delete(*self.ast_tree.get_children())
        root_id = self.ast_tree.insert("", "end", text="Program")
        for idx, ast in enumerate(asts):
            unit_text, lineno = units[idx]
            if ast is None:
                self.ast_tree.insert(root_id, "end", text=f"[Unit at line {lineno}] (parse failed)")
                continue
            # Each unit is shown as child under Program
            try:
                u_id = self.ast_tree.insert(root_id, "end", text=f"[Unit at line {lineno}] {type(ast).__name__}")
                build_ast_tree(self.ast_tree, u_id, ast)
            except Exception:
                self.ast_tree.insert(root_id, "end", text=f"[Unit at line {lineno}] {repr(ast)}")

        self.ast_tree.item(root_id, open=True)

        # Print parse errors (if any)
        if parse_errors:
            for ln, msg in parse_errors:
                self.append_output(f"Parse error at line {ln}: {msg}\n")

        # Third pass: evaluate ASTs sequentially, capture VISIBLE output
        for idx, ast in enumerate(asts):
            unit_text, lineno = units[idx]
            if ast is None:
                continue
            # Capture stdout from evaluator (VISIBLE uses print)
            old_stdout = sys.stdout
            buf = io.StringIO()
            sys.stdout = buf
            try:
                res = evaluator.eval(ast)
            except EvalError as ee:
                sys.stdout = old_stdout
                captured = buf.getvalue()
                if captured:
                    self.append_output(captured)
                self.append_output(f"Runtime error at line {lineno}: {ee}\n")
                # update symbol table and continue
                self.populate_ST(symbol_table)
                continue
            except Exception:
                sys.stdout = old_stdout
                captured = buf.getvalue()
                if captured:
                    self.append_output(captured)
                self.append_output(f"Unexpected runtime error at line {lineno}:\n{traceback.format_exc()}\n")
                self.populate_ST(symbol_table)
                continue
            finally:
                sys.stdout = old_stdout

            # Append any printed output
            captured = buf.getvalue()
            if captured:
                self.append_output(captured)

            # COMMENT OUT NYO TO PARA DI MAGPRINT NG DOBLE
            # if res is not None:
            #    self.append_output(f"=> {res}\n")

            # refresh symbol table after each unit
            self.populate_ST(symbol_table)



    def populate_ST(self, symbol_table):
        # Clear existing
        self.sym_tree.delete(*self.sym_tree.get_children())
        # symbol_table.symbols is dict: name -> Symbol 
        for name, sym in symbol_table.symbols.items():
            ty = getattr(sym, "category", "NOOB")
            val = getattr(sym, "value", "NOOB")
            # Insert with name in #0 column, type and value in other columns
            self.sym_tree.insert("", "end", text=name, values=(ty, val))


    # nagfefreeze ag may gimmeh, so we opted nlang na gumamit ng popup
    def popup_input(self, varname):
        """Show a blocking popup asking for input for GIMMEH."""
        win = tk.Toplevel(self)
        win.title(f"GIMMEH {varname}")
        win.geometry("320x130")
        win.transient(self)
        win.grab_set()

        ttk.Label(win, text=f"Input for {varname}:").pack(pady=(10,5))

        entry = ttk.Entry(win)
        entry.pack(pady=5)
        entry.focus()

        result = {"value": None}

        def commit(event=None):
            result["value"] = entry.get()
            win.destroy()

        # Button
        ttk.Button(win, text="OK", command=commit).pack(pady=10)

        # Enter key triggers OK
        entry.bind("<Return>", commit)
        win.bind("<Return>", commit)

        self.wait_window(win)
        return result["value"]



# MAIN
if __name__ == "__main__":
    app = LInterpreterGUI()
    starter = """HAI 1.2
VISIBLE "Hello, LOLCODE GUI!"
I HAS A x ITZ 5
VISIBLE SUM OF x AN 10
KTHXBYE
"""
    app.editor.insert("1.0", starter)
    app.mainloop()
