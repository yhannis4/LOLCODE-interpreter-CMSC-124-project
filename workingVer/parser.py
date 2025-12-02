


"""
Main program parser and executor for LOLCode.
"""
import re
from tokenizer import *
from datatype import *
from evaluators import *
from errors import *


def exec_program(lines, symtab):
    """
    lines: list of source lines (strings)
    symbol table: dict for variables 
    """

    i = 0

    in_wazzup = False
    wazzup_done = False
    in_switch = False #these variables are used to identify whether the index is currently 
    # in certain code blocks such as switch statements and the WAZZUP block

    functions = {}

    while i < len(lines):

        line = lines[i].strip()
 
        if line == "OBTW": #for multiline comments, skip until TLDR 

            i += 1
            while i < len(lines) and lines[i].strip() != "TLDR": #content of OBTW ... TLDR
                i += 1
            if i == len(lines):
                raise EvalError("Unterminated OBTW ... TLDR comment")
            i += 1
            continue
       
        if line == "" or line.startswith("BTW"): #handling BTW comments , single line
            i += 1
            continue

      
        tokens = tokenize_line(lines[i]) #tokenizer/lexer , this also implements removing BTW to make sure
        if not tokens:
            i += 1
            continue

        first = tokens[0]

        # Program start/end keywords HAI / KTHXBYE - we can ignore or use as markers
        if first == "HAI":
            i += 1
            continue
        if first == "KTHXBYE":
            break

        if line == "WAZZUP":
            
            if in_wazzup or wazzup_done: #we use the in-wazzup flag to know if we can declare variables
                raise EvalError("Duplicate WAZZUP block detected")
            in_wazzup = True
            i += 1
            continue

        if line == "BUHBYE": #same principle: use the in_wazzup flag

            if not in_wazzup:
                print(in_wazzup)
                raise EvalError("BUHBYE detected without WAZZUP")
            in_wazzup = False
            wazzup_done = True
            i += 1
            continue

        # I HAS A var [ITZ <expr>] 
        if first == "I" and len(tokens) >= 3 and tokens[1] == "HAS" and tokens[2] == "A":

            if not in_wazzup: #CANNOT declare if not in WAZZUP block
                raise EvalError("Variables MUST be declared inside a WAZZUP ... BUHBYE block")

            else:

                if len(tokens) < 4:
                    raise EvalError("Invalid I HAS A declaration")
                varname = tokens[3] # I0 HAS1 A2 [3]

                if varname in symtab: #check if variable was already declared
                    raise EvalError(f"Variable '{varname}' already declared")
                
                #default value is NOOB
                symtab[varname] = make_noob()

                #if ITZ present then evaluate the expression after it
                if len(tokens) >= 5 and tokens[4] == "ITZ":
                    # evaluate expression from token index 5 onward
                    idx = [5]
                    val = eval_expr(tokens, idx, symtab)
                    symtab[varname] = val
                i += 1
                continue

#======================================================
#======================OTHER CODE BLOCKS (LOOPS, IF ELSE, FUNCTIONS, ETC)
#=====================================================

        

        if first == "HOW" and tokens[1] == "IZ" and tokens[2] == "I":

            fname = tokens[3]   #set the function name and its parameters
            params = []

            # HOW IZ I fname YR params AN YR param2 ...

            j = 4  #set to 4 since we left off from function name tokens[3] 
            while j < len(tokens): 
                
                if tokens[j] == "YR":
                    params.append(tokens[j+1])
                    j += 2 # +2 to skip YR and param1
                else:
                    j += 1

            i += 1
            body = [] #function code body; to be executed/evaluated

            while i < len(lines) and lines[i].strip() != "IF U SAY SO": #while not terminated
                body.append(lines[i].strip())
                i += 1

            if i == len(lines):
                raise EvalError("Function missing IF U SAY SO terminator")
            
            functions[fname] = {
                "params": params,
                "body": body
            } #for easier access, store the parameters and the body in a dict

            i += 1
            continue


        if first == "I" and len(tokens) >= 3 and tokens[1] == "IZ": #calling a function

            fname = tokens[2]

            if fname not in functions: #mini symbol table ?? but its functions
                raise EvalError(f"Undefined function '{fname}'")

            # gather argument expressions
            args = []
            idx = 3

            while idx < len(tokens):

                if tokens[idx] == "YR":
                    v = eval_expr(tokens, [idx+1], symtab) #evaluate expression of expression/argument after YR
                    args.append(v)
                    idx += 2 #go to next YR
                elif tokens[idx] == "MKAY": #terminate function call
                    break
                else:
                    idx += 1

            f = functions[fname]

            if len(args) != len(f["params"]): #something wrong if args do not match up with expected params
                raise EvalError(f"Function '{fname}' expects {len(f['params'])} args")

            # Create a LOCAL symbol table for the function to use
            local = {"IT": make_noob()} #initialized with IT

            #this for loop will "MAP" the parameters to the arguments given
            #then, in the local symbol table, the values and parameters(variables) are placed
            for p, v in zip(f["params"], args):
                local[p] = v

        
            try: 
                #Execute function body using the same exec_program
                exec_program(f["body"], local) 
                returned_value = make_noob() #this is default if no FOUND YR or GTFO

            except FunctionReturn as fr: #returns the value if FOUND YR is found, since FunctionReturn exception is raised.
                returned_value = fr.value

            symtab["IT"] = returned_value

            i += 1
            continue

        if first == "GTFO": #exiting the switch or function
            if in_switch == True:
                raise SwitchBreak()
            else:
                raise FunctionReturn(make_noob())
        
        if first == "FOUND": #for return values in a function (uses an expression)
            
            if len(tokens) < 3 or tokens[1] != "YR":
                raise EvalError("FOUND must be followed by YR <expression>")
            
            idx = [2]
            ret_val = eval_expr(tokens, idx, symtab)

            raise FunctionReturn(ret_val)

        # Assignment: <variable> R <expr>
        if len(tokens) >= 3 and re.fullmatch(r'[A-Za-z][A-Za-z0-9_]*', tokens[0]) and tokens[1] == "R":
           
            varname = tokens[0]
            if varname not in symtab:
                raise EvalError(f"Assignment to undeclared variable '{varname}'")
            idx = [2]
            val = eval_expr(tokens, idx, symtab)
            symtab[varname] = val
            # per spec, assignment result stored in variable (not IT), but expression also stores result in IT implicitly
            symtab["IT"] = val
            i += 1
            continue

        # VISIBLE (print) - infinite arity. tokens: VISIBLE <expr> [AN <expr> ...]
        if first == "VISIBLE":
            idx = [1]
            parts = []
            if idx[0] >= len(tokens):
                # nothing to print -> print newline
                print()
            else:
                parts.append(eval_expr(tokens, idx, symtab))
                while current_token(tokens, idx) == "AN" or current_token(tokens, idx) == "+":
                    idx[0] += 1
                    parts.append(eval_expr(tokens, idx, symtab))
                yarns = [to_yarn(p)[1] for p in parts]
                print("".join(yarns))
            i += 1
            continue

        if first == "GIMMEH":

            if len(tokens) != 2:
                raise EvalError("GIMMEH must be followed by a single variable")
            varname = tokens[1]

            if varname not in symtab:
                raise EvalError(f"GIMMEH into undeclared variable '{varname}'")

            try:
                s = input() #userinput
            except EOFError:
                s = ""

            symtab[varname] = make_yarn(s)
            symtab["IT"] = symtab[varname]
            i += 1
            continue

       
        if first == "MAEK": #type cast, stores into IT variable
            idx = [0]
            val = eval_expr(tokens, idx, symtab)
            symtab["IT"] = val
            i += 1
            continue


#IF ELSE
        if first == "O" and len(tokens) >= 2 and tokens[1] == "RLY?":

            current_troof = to_troof(symtab.get("IT", make_noob()))[1]
            i += 1 #continue until YA RLY

            if i >= len(lines) or lines[i].strip() != "YA RLY":
                raise EvalError("Missing YA RLY after O RLY?")
             
            i += 1
                         
            if_block = [] #collect lines for if-block until NO WAI or OIC

            while i < len(lines) and lines[i].strip() not in ("NO WAI", "OIC"):
                if_block.append(lines[i])
                i += 1

            else_block = [] #same, collect until OIC

            if i < len(lines) and lines[i].strip() == "NO WAI":
                i += 1
                while i < len(lines) and lines[i].strip() != "OIC":
                    else_block.append(lines[i])
                    i += 1

            # the current line should be OIC
            if i >= len(lines) or lines[i].strip() != "OIC":
                raise EvalError("Missing OIC to close if")
            
            # execute either block
            if current_troof:
                exec_program(if_block, symtab)
            else:
                exec_program(else_block, symtab)
            i += 1
            continue

 # SWITCH     
        if first == "WTF?": #kinda similar to if else block

            in_switch = True #for raising the break exception, we use the flag

            # find cases until OIC
            i += 1
            it_val = symtab.get("IT", make_noob())
            executed = False #flag to check if an OMG is executed already
            default_block = None

            while i < len(lines):

                l = lines[i].strip()

                if l == "OIC": #terminate switch case statement
                    i += 1
                    break

                if l.startswith("OMG "):

                    case_tok = l.split(" ",1)[1].strip()
                    c_tokens = tokenize_line(case_tok) #literal value
                    if not c_tokens:
                        raise EvalError("Invalid OMG case")
                    idx = [0]
                    case_val = eval_expr(c_tokens, idx, symtab)

                    #If equal to IT, execute block until next OMG/OMGWTF/OIC
                    if compare_values(it_val, case_val) and not executed: #if it value and case value are equal

                        i += 1
                        block = [] #same idea as previously used; collect lines for a code block under OMG
                        while i < len(lines) and not (lines[i].strip().startswith("OMG") or lines[i].strip().startswith("OMGWTF") or lines[i].strip() == "OIC"):
                            block.append(lines[i])
                            i += 1

                        try:
                            exec_program(block, symtab)

                        except SwitchBreak:

                            while i < len(lines) and lines[i].strip() != "OIC":
                                i += 1
                                executed = True  # Already executed a case
                                continue
                            in_switch = False
                        
                        executed = True
                        # if executed, skip further cases until OIC
                    else:
                        # skip its code block
                        i += 1
                        while i < len(lines) and not (lines[i].strip().startswith("OMG") or lines[i].strip().startswith("OMGWTF") or lines[i].strip() == "OIC"):
                            i += 1

                elif l == "OMGWTF":
                    # default block
                    i += 1
                    block = []
                    while i < len(lines) and not (lines[i].strip().startswith("OMG") or lines[i].strip() == "OIC"):
                        block.append(lines[i])
                        i += 1
                    default_block = block
                else:
                    i += 1

            # execute default if executed is still false
            if not executed and default_block is not None:
                exec_program(default_block, symtab)
            continue

# LOOPS IM IN YR label UPPIN|NERFIN YR var TIL|WILE expr
        if first == "IM" and len(tokens) >= 2 and tokens[1] == "IN":

            if len(tokens) < 6:
                raise EvalError("Invalid IM IN YR loop header")
            if tokens[2] != "YR":
                raise EvalError("Expected YR after IM IN")
            
            label = tokens[3]
            op = tokens[4]  # UPPIN or NERFIN , inc or dec

            # next should be YR
            if tokens[5] != "YR":
                raise EvalError("Expected YR after UPPIN/NERFIN")
            
            varname = tokens[6] if len(tokens) > 6 else None

            if varname is None or varname not in symtab:
                raise EvalError("Loop variable missing or undeclared")
            
            # TIL or WILE 
            cond_type = None
            cond_tokens = None

            if len(tokens) > 7:
                if tokens[7] in ("TIL","WILE"):
                    cond_type = tokens[7]
                    cond_tokens = tokens[8:]

            # collect body lines until matching IM OUTTA YR <label>
            body_lines = []
            i += 1

            while i < len(lines):
                if lines[i].strip().startswith("IM OUTTA YR"):

                    parts = lines[i].strip().split()
                    if len(parts) >= 4 and parts[3] == label:
                        break
                    else:
                        body_lines.append(lines[i]) #if not yet terminated, just append
                        i += 1
                else:
                    body_lines.append(lines[i])
                    i += 1
            else:
                raise EvalError("Missing IM OUTTA YR for loop")
   
            while True:
                # execute body
                exec_program(body_lines, symtab)

                # apply increment/decrement
                if op == "UPPIN":
                    v = symtab[varname]
                    nv = to_numbr(v)
                    symtab[varname] = make_numbr(nv[1] + 1)

                elif op == "NERFIN":
                    v = symtab[varname]
                    nv = to_numbr(v)
                    symtab[varname] = make_numbr(nv[1] - 1)

                else:
                    raise EvalError(f"Unknown loop op {op}")
                
                if cond_type is None:
                    break

                else:
                    idx = [0]
                    cond_val = eval_expr(cond_tokens, idx, symtab) if cond_tokens else make_troof(False)
                    troof = to_troof(cond_val)[1] #store the value of the expression to the troof to 'guide' the loop

                    if cond_type == "TIL":
                        # repeat while condition is FAIL
                        if troof:
                            break
                    else:  # WILE
                        #repeat while condition is WIN
                        if not troof:
                            break

            i += 1
            continue


        #no matches get evaluated as an expression
        try:
            idx = [0]
            val = eval_expr(tokens, idx, symtab)
            symtab["IT"] = val
            i += 1
            continue
        except EvalError as e:
            raise EvalError(f"Unknown or unsupported statement at line {i+1}: {' '.join(tokens)} -> {e}")
