


from datatype import *
from errors import *
from tokenizer import *

def current_token(tokens, idx): #wcurrent token of the tokens 

    return tokens[idx[0]] if idx[0] < len(tokens) else None

def consume_token(tokens, idx, expected=None): #move up on the list of tokens

    ctokn = current_token(tokens, idx)

    if ctokn is None:
        raise EvalError(f"Unexpected end of tokens, expected {expected}")
    
    idx[0] += 1

    if expected is not None and ctokn != expected:
        raise EvalError(f"Expected token '{expected}', got '{ctokn}'")
    
    return ctokn

"""
==============================
Function for evaluating the atomic expressions/elements, such as literals, identifiers, etc

==============================
"""

def eval_atom(tokens, idx, symtab): 

    tokn = current_token(tokens, idx)

    if tokn is None:
        raise EvalError("Unexpected end of tokens while parsing atomic expression")

    literal = parse_literal_token(tokn)
    if literal is not None:
        idx[0] += 1
        return literal

    #enforce rules on variable names and identifiers
    if re.fullmatch(r'[A-Za-z][A-Za-z0-9_]*', tokn): #given a pattern (alphanumeric allowed) search token for a fullmatch
        idx[0] += 1
        name = tokn
        if name not in symtab: #check if variable is already declared or not
            raise EvalError(f"Variable '{name}' not declared")
        
        t, v = symtab[name] #get values from the symbol table
        return (t, v) #basically this is like when a variable name is called, this retrieves its value
    #Otherwise, unknown atom
    raise EvalError(f"Unexpected token while parsing atom: {tokn}")

"""
==============================
Function for evaluating expressions, operands etc.

takes the current token, seeks the next two/x tokens to verify/check the operand

if it doesn't fit any of the if statements, then it falls to eval_atom instead.
==============================
"""

def eval_expr(tokens, idx, symtab):

    tok = current_token(tokens, idx)
    if tok is None:
        raise EvalError("Unexpected end of tokens while parsing expression")

    def seek_next(words):
        #Check if the next N tokens match the words 
        if idx[0] + len(words) > len(tokens): return False
        return all( 
            tokens[idx[0]+i] == words[i] for i in range(len(words))     
        ) #returns true if it all matches the words list   

#============================
# OPERATIONS 
#============================

    if seek_next(["BIGGR","OF"]):

        idx[0] += 2

        left = eval_expr(tokens, idx, symtab) 

        #WE use eval_expr here because we can nest multiple operands
        #so nesting could loop until it becomes an atom, which eval_expr defaults to

        consume_token(tokens, idx, "AN") #consumes current token, expects "AN"
        right = eval_expr(tokens, idx, symtab)

        return eval_biggr(left, right)
    
    if seek_next(["SMALLR","OF"]):

        idx[0] += 2

        left = eval_expr(tokens, idx, symtab)
        consume_token(tokens, idx, "AN")
        right = eval_expr(tokens, idx, symtab)
        
        return eval_smallr(left, right)
    
    if seek_next(["SUM","OF"]):

        idx[0] += 2

        left = eval_expr(tokens, idx, symtab)

        consume_token(tokens, idx, "AN")
        right = eval_expr(tokens, idx, symtab)
        return eval_sum(left, right)
    
    if seek_next(["DIFF","OF"]):

        idx[0] += 2

        left = eval_expr(tokens, idx, symtab)
        consume_token(tokens, idx, "AN")
        right = eval_expr(tokens, idx, symtab)

        return eval_diff(left, right)
    
    if seek_next(["PRODUKT","OF"]):

        idx[0] += 2

        left = eval_expr(tokens, idx, symtab)
        consume_token(tokens, idx, "AN")
        right = eval_expr(tokens, idx, symtab)

        return eval_produkt(left, right)
    
    if seek_next(["QUOSHUNT","OF"]):

        idx[0] += 2

        left = eval_expr(tokens, idx, symtab)
        consume_token(tokens, idx, "AN")
        right = eval_expr(tokens, idx, symtab)

        return eval_quoshunt(left, right)
    
    if seek_next(["MOD","OF"]):

        idx[0] += 2

        left = eval_expr(tokens, idx, symtab)
        consume_token(tokens, idx, "AN")
        right = eval_expr(tokens, idx, symtab)

        return eval_mod(left, right)
    
    

    #SMOOSH has infinite arity
    if tok == "SMOOSH":

        idx[0] += 1 #'consumes' SMOOSH to move on to its argument
        parts = []

        parts.append(eval_expr(tokens, idx, symtab))  #evaluate and append the first one

        while current_token(tokens, idx) == "AN": #skipping AN then appending the argument after it
            idx[0] += 1                           
            parts.append(eval_expr(tokens, idx, symtab))

        #concatenate after converting each to yarn
        yarns = [to_yarn(p)[1] for p in parts]
        return make_yarn("".join(yarns))


    if seek_next(["BOTH","OF"]): #and operator

        idx[0] += 2

        left = eval_expr(tokens, idx, symtab)
        consume_token(tokens, idx, "AN")
        right = eval_expr(tokens, idx, symtab)
    
        return make_troof(to_troof(left)[1] and to_troof(right)[1])
    
    if seek_next(["EITHER","OF"]): #or operator

        idx[0] += 2

        left = eval_expr(tokens, idx, symtab)
        consume_token(tokens, idx, "AN")
        right = eval_expr(tokens, idx, symtab)

        return make_troof(to_troof(left)[1] or to_troof(right)[1])
    
    if seek_next(["WON","OF"]):  #xor operator

        idx[0] += 2

        left = eval_expr(tokens, idx, symtab)
        consume_token(tokens, idx, "AN")
        right = eval_expr(tokens, idx, symtab)

        return make_troof(bool(to_troof(left)[1]) ^ bool(to_troof(right)[1]))
    
#=============================================
# Single operators / unary
#=============================================

    if tok == "NOT":

        idx[0] += 1
        val = eval_expr(tokens, idx, symtab)
        return make_troof(not to_troof(val)[1])

    if seek_next(["ALL","OF"]): #infinite args , AND operation on all of them

        idx[0] += 2

        left = eval_expr(tokens, idx, symtab) 
        final = to_troof(left)[1] # assign a FINAL value for the boolean, this will be updated as the ANDs continue

        while current_token(tokens, idx) == "AN": #for every argument, immediately use AND operator on it for simplicity
            idx[0] += 1
            v = eval_expr(tokens, idx, symtab)
            final = final and to_troof(v)[1]

        consume_token(tokens, idx, "MKAY")
        return make_troof(final)
    
    if seek_next(["ANY","OF"]): #inf args OR operation

        idx[0] += 2

        left = eval_expr(tokens, idx, symtab)
        res = to_troof(left)[1] #same idea as ALL OF

        while current_token(tokens, idx) == "AN":
            idx[0] += 1
            v = eval_expr(tokens, idx, symtab)
            res = res or to_troof(v)[1]

        consume_token(tokens, idx, "MKAY")
        return make_troof(res)

 
    if seek_next(["BOTH","SAEM"]): # == , equal

        idx[0] += 2

        left = eval_expr(tokens, idx, symtab) #this is a tuple
        consume_token(tokens, idx, "AN")
        right = eval_expr(tokens, idx, symtab)

        eq = compare_values(left, right)
        return make_troof(eq)

    if seek_next(["DIFFRINT"]): # != ,not equal

        idx[0] += 1

        left = eval_expr(tokens, idx, symtab)
        consume_token(tokens, idx, "AN")
        right = eval_expr(tokens, idx, symtab)

        eq = compare_values(left, right)
        return make_troof(not eq) # remember the NOT , since this is != not equal

    
    if tok == "MAEK": # MAEK <expr> A <TYPE>
        
        idx[0] += 1
        inner = eval_expr(tokens, idx, symtab) #skip MAEK keyword, evaluate first arg
        
        # next token should be 'A'
        consume_token(tokens, idx, "A")
        
        newType = consume_token(tokens, idx)  # e.g., NUMBR NUMBAR YARN TROOF
        return maek_cast(inner, newType)

    # Default, evaluate atom (literal or variable)
    return eval_atom(tokens, idx, symtab)

# ============================================
# rules
# - if both operands NUMBR => NUMBR
# - if any NUMBAR => NUMBAR
# - errors if cannot cast
# ============================================

def convert_operands(a, b): #WILL be used for the succeeding functions for arithmetic operations

    if is_numbar(a) or is_numbar(b): #case 1, only 1 is a NUMBAR
        # convert both to NUMBAR
        a_nb = to_numbar(a)
        b_nb = to_numbar(b)
        return a_nb[1], b_nb[1], "NUMBAR"
    else:
        # convert both to NUMBR 
        a_nb = to_numbr(a)
        b_nb = to_numbr(b)
        return a_nb[1], b_nb[1], "NUMBR"

def eval_sum(left, right):

    x, y, otype = convert_operands(left, right)

    if otype == "NUMBAR":
        return make_numbar(x + y) #python add if verified NUMBAR or NUMBR
    else:
        return make_numbr(x + y)

def eval_diff(left, right):

    x, y, otype = convert_operands(left, right)

    if otype == "NUMBAR":
        return make_numbar(x - y)
    else:
        return make_numbr(x - y)

def eval_produkt(left, right):

    x, y, otype = convert_operands(left, right)

    if otype == "NUMBAR":
        return make_numbar(x * y)
    else:
        return make_numbr(x * y)

def eval_quoshunt(left, right):
    
    x, y, otype = convert_operands(left, right)

    if y == 0:                                  # NOTE: CATCH DIV BY ZERO
        raise EvalError("Division by zero")
    if otype == "NUMBAR":
        return make_numbar(x / y)
    else:
        # if both integer then floor
        return make_numbr(x // y)

def eval_mod(left, right):

    x, y, otype = convert_operands(left, right)

    if y == 0:
        raise EvalError("Modulo by zero")
    if otype == "NUMBAR":
        return make_numbar(x % y)
    else:
        return make_numbr(x % y)

def eval_biggr(left, right):

    x, y, otype = convert_operands(left, right)

    if otype == "NUMBAR":
        return make_numbar(max(x, y))
    else:
        return make_numbr(max(x, y))

def eval_smallr(left, right):

    x, y, otype = convert_operands(left, right)

    if otype == "NUMBAR":
        return make_numbar(min(x, y))
    else:
        return make_numbr(min(x, y))


def compare_values(a, b): # default of this is equal == , so use NOT if we use DIFFRNT

    at, av = a #categorize / separate into type and value, since the args are tuples
    bt, bv = b

    if at == bt: #since both types are the same, then return == of both values no problem
        return av == bv

    if (is_numbr(a) and is_numbar(b)) or (is_numbar(a) and is_numbr(b)):
        return float(av) == float(bv) #typecast to float then compare
    
    #cases when one is a yarn; typecast YARN first
    if is_yarn(a) and (is_numbar(b) or is_numbr(b)):
        try:
            parsedYarn = float(av) if '.' in av else int(av) #float if it detects the decimal point otherwise make int
            return parsedYarn == bv
        except:
            return False
        
    if is_yarn(b) and (is_numbar(a) or is_numbr(a)):
        try:
            parsedYarn = float(bv) if '.' in bv else int(bv)
            return parsedYarn == av
        except:
            return False

    return False
