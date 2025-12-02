from LAnalyzerTokenNLexer import Lexer
from LParser import Parser, ParserError
from LEvaluator import Evaluator, SymbolTable, EvalError
from LNodes import *


# ============ MENU ============

def menu():
    while True:
        print("\n[CHOOSE WHAT TO DO:]")
        print("[1] Terminal")
        print("[2] File")
        choice = input("ENTER OPTION: ").strip()

        if choice == "1":
            return terminalMode()
        elif choice == "2":
            path = input("Enter file path: ").strip()
            return runFile(path)
        else:
            print("[ERROR] Invalid choice.\n")


# ============ HAI CHECKER ============

def openedCorrectly():
    while True:
        prompt = input("")
        if prompt.startswith("HAI"):
            parts = prompt.split()
            if len(parts) == 2 and parts[1].replace('.', '', 1).isdigit():
                print(f"[SYSTEM]: LOLCODE version {parts[1]} detected.\n")
                return True
            else:
                print("[ERROR] Invalid version, expected HAI <number>")
        else:
            print("[ERROR] Program must start with HAI <number>")


# ============ FILE MODE ============

def runFile(path):
    try:
        lines = open(path, "r", encoding="utf-8").readlines()
    except:
        print("[ERROR] Cannot open file.")
        return

    # Strip block comments OBTW ... TLDR
    outLines = []
    skip = False
    for ln in lines:
        up = ln.strip().upper()
        if up.startswith("OBTW"):
            skip = True
            continue
        if skip:
            if up.startswith("TLDR"):
                skip = False
            continue
        outLines.append(ln.rstrip("\n"))

    # Shared runtime table
    symbol_table = SymbolTable()
    evaluator = Evaluator(symbol_table)

    found_hai = False
    found_kthxbye = False

    block_mode = False
    block_type = None
    block_buffer = []
    loop_name = None

    def starts_block(line):
        up = line.strip().upper()
        if up.startswith("O RLY?"): return "IF"
        if up.startswith("WTF?"): return "SWITCH"
        if up.startswith("HOW DUZ I"): return "FUNC"
        if up.startswith("IM IN YR"): return "LOOP"
        return None

    def ends_block(line, block_type, loop_name=None):
        up = line.strip().upper()
        if block_type == "IF" and up == "OIC": return True
        if block_type == "SWITCH" and up == "OIC": return True
        if block_type == "FUNC" and up == "IF U SAY SO": return True
        if block_type == "LOOP" and up == f"IM OUTTA YR {loop_name}".upper(): return True
        return False

    # MAIN FILE LOOP
    for idx, line in enumerate(outLines, start=1):

        if not line.strip():
            continue

        print(f"\n[LINE {idx}] {line}")

        # ================= BLOCK MODE ==================
        if block_mode:
            block_buffer.append(line)

            if ends_block(line, block_type, loop_name):
                # End of block → evaluate whole block as one unit
                full_block = "\n".join(block_buffer)
                lexer = Lexer(full_block, lineNum=idx)
                tokens = lexer.createTokens()
                print("TOKENS:", tokens)

                try:
                    parser = Parser(tokens, symbol_table)     # <-- FIXED
                    ast = parser.parse()
                    print("AST:", ast)

                    result = evaluator.eval(ast)
                    if result is not None:
                        print("=>", result)

                    if isinstance(ast, ProgramStartNode): found_hai = True
                    if isinstance(ast, ProgramEndNode):   found_kthxbye = True

                except (ParserError, EvalError) as e:
                    print("ERROR:", e)

                # Reset block mode
                block_buffer = []
                block_mode = False
                block_type = None
                loop_name = None

            continue

        # ================= START OF BLOCK ==================
        bt = starts_block(line)
        if bt:
            block_mode = True
            block_type = bt
            block_buffer = [line]

            if bt == "LOOP":
                parts = line.strip().split()
                loop_name = parts[3]

            continue

        # ================= SINGLE STATEMENT ==================
        lexer = Lexer(line, lineNum=idx)
        tokens = lexer.createTokens()
        print("TOKENS:", tokens)

        try:
            parser = Parser(tokens, symbol_table)  # <-- FIXED
            ast = parser.parse()
            print("AST:", ast)

            result = evaluator.eval(ast)
            if result is not None:
                print("=>", result)

            if isinstance(ast, ProgramStartNode): found_hai = True
            if isinstance(ast, ProgramEndNode):   found_kthxbye = True

        except (ParserError, EvalError) as e:
            print("ERROR:", e)

    # final warnings
    if not found_hai:
        print("\n[NOTICE] No program start (HAI <version>) found.")
    if not found_kthxbye:
        print("[NOTICE] No program end (KTHXBYE) found.")


# ============ TERMINAL MODE ============

def terminalMode():
    openedCorrectly()

    symbol_table = SymbolTable()
    evaluator = Evaluator(symbol_table)

    while True:
        cmd = input("[SYSTEM]: ").strip()
        if cmd.upper() == "KTHXBYE":
            print("Exiting.")
            break

        lexer = Lexer(cmd, lineNum=1)
        tokens = lexer.createTokens()

        print("################ CREATED TOKENS ################")
        print(tokens)
        print("################################################")

        try:
            parser = Parser(tokens, symbol_table)
            ast = parser.parse()
            print("AST:", ast)

            result = evaluator.eval(ast)
            if result is not None:
                print("=>", result)
        except (ParserError, EvalError) as e:
            print("ERROR:", e)


if __name__ == "__main__":
    menu()
