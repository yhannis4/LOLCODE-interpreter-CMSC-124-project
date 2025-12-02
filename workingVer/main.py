

"""
CMSC 124 python-written LOLCODE interpreter.

CENTENO
JAMISON
PRUDENCIO


"""

import re
import sys
from parser import *
from datatype import *
from displayTokenizer import *

def run_file(path):

    with open(path, 'r', encoding='utf-8') as f: #open the file and read its lines
        raw = f.readlines()
    
    # Find HAI and KTHXBYE
    start = 0
    while start < len(raw) and raw[start].strip() != "HAI":
        start += 1

    if start == len(raw) or start < len(raw) and start >= 1:
        print("No HAI found!")
        raise EvalError("LOLCODE programs must start with HAI keyword")
    else: 
        start = 0
    
    end = start
    while end < len(raw) and raw[end].strip() != "KTHXBYE":
        end += 1
    
    program_lines = raw[start:end+1] if end < len(raw) else raw[start:]
    symtab = {"IT": make_noob()} #initialize IT variable to NOOB
    
    try:
        exec_program(program_lines, symtab)
    except EvalError as e:
        print(f"Runtime error: {e}")
    except Exception as e:
        print(f"Unhandled error: {e}")
    
    tokens = d_tokenize_file(program_lines)
    # print("TOKENS ", tokens)

    print("\n--- Tokens ---") #lexemes and its types
    for tok in tokens:
        print(f"{tok['lexeme']:12} | {tok['type']}")

    #print symbol table
    print("\n--- Symbol Table ---")
    for k, v in symtab.items():
        print(f"{k} : {v[0]} = {v[1]}")


if __name__ == "__main__":
    run_file(sys.argv[1])
