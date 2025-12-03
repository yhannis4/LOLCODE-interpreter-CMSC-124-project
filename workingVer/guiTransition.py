from parser import exec_program
from datatype import make_noob
from displayTokenizer import d_tokenize_file
from errors import EvalError

def run_lolcode_from_gui(lines):
    start = 0
    while start < len(lines) and lines[start].strip() != "HAI":
        start += 1

    if start == len(lines):
        raise EvalError("No HAI found!")

    end = start
    while end < len(lines) and lines[end].strip() != "KTHXBYE":
        end += 1

    program_lines = lines[start:end+1]

    symtab = {"IT": make_noob()}

    import io, sys
    old_stdout = sys.stdout
    sys.stdout = cap = io.StringIO()

    try:
        exec_program(program_lines, symtab)
    except Exception as e:
        print("ERROR:", e)

    sys.stdout = old_stdout
    output = cap.getvalue()

    tokens = d_tokenize_file(program_lines)

    return output, tokens, symtab
