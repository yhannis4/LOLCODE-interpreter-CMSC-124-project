from LAnalyzerTokenNLexer import Lexer
from LParser import Parser, Evaluator, ParserError, EvalError, ProgramStartNode, ProgramEndNode, SymbolTable, FunctionDefNode


#menu for user to choose to interpret line by line or a whole file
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


def runFile(path):
    try:
        lines = open(path, "r", encoding="utf-8").readlines()
    except:
        print("[ERROR] Cannot open file.")
        return

    # Handle OBTW/TLDR comments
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

    found_hai = False
    found_kthxbye = False

    symbol_table = SymbolTable()

    idx = 0
    while idx < len(outLines):
        line = outLines[idx]
        if not line.strip():
            idx += 1
            continue

        print(f"\n[LINE {idx}] {line}")

        lexer = Lexer(line, lineNum=idx)
        tokens = lexer.createTokens()
        #print("TOKENS:", tokens)

        try:
            parser = Parser(tokens, symbol_table)
            ast = parser.parse()
            if isinstance(ast, FunctionDefNode):
                # Collect function body until IF U SAY SO
                body_lines = []
                idx += 1

                while idx < len(outLines):
                    func_line = outLines[idx].strip()
                    if func_line.upper() == "IF U SAY SO":
                        idx += 1
                        break

                    if func_line:  # Skip empty lines
                        body_lines.append(outLines[idx])
                    idx += 1

                # Parse function body
                body_nodes = []
                for body_line in body_lines:
                    lex = Lexer(body_line)
                    toks = lex.createTokens()
                    p = Parser(toks, symbol_table)
                    body_nodes.append(p.parse())

                ast.body = body_nodes
            evaluator = Evaluator(parser.symbol_table)
            print(symbol_table)

            if isinstance(ast, ProgramStartNode):
                found_hai = True
            if isinstance(ast, ProgramEndNode):
                found_kthxbye = True

            result = evaluator.eval(ast)
            if result is not None:
                print("=>", result)

        except (ParserError, EvalError) as e:
            print(e)

        idx += 1

    # not as strict when doing line by line in terminal, just an fyi when reading a file
    if not found_hai:
        print("\n[NOTICE] No program start (HAI <version>) found.")
    if not found_kthxbye:
        print("[NOTICE] No program end (KTHXBYE) found.")


def terminalMode():
    # wait for HAI to open program, starts only when it's used (as long as may HAI and number, ok magstart)
    # commented out print statements, for easier readability when showing how it works, just uncomment if needed
    openedCorrectly()
    symbol_table = SymbolTable()

    while True:
        cmd = input("[SYSTEM]: ").strip()
        if cmd.upper() == "KTHXBYE":
            print("Exiting.")
            break

        lexer = Lexer(cmd, lineNum=1)
        tokens = lexer.createTokens()
        #print("################ CREATED TOKENS ################")
        #print(tokens)
        #print("################################################")

        try:
            parser = Parser(tokens, symbol_table)
            ast = parser.parse()
            evaluator = Evaluator(parser.symbol_table)
            #print("AST:", ast)
            result = evaluator.eval(ast)
            if result is not None:
                print("=>", result)
        except (ParserError, EvalError) as e:
            print(e)


if __name__ == "__main__":
    menu()
