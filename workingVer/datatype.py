

import re

#===================================
#make a tuple with the correct datatype
#returns tuples of format: <type>, <value>
# AKA TYPECASTING
#===================================

def make_numbr(i: int):
    return ("NUMBR", int(i))

def make_numbar(f: float):
    return ("NUMBAR", float(f))

def make_yarn(s: str):
    return ("YARN", str(s))

def make_troof(b: bool):
    return ("TROOF", True if b else False)

def make_noob():
    return ("NOOB", None)

#checkers to verify if the variable type is what it is. var[0] since it is a tuple
def is_noob(var): return var[0] == "NOOB"
def is_numbr(var): return var[0] == "NUMBR"
def is_numbar(var): return var[0] == "NUMBAR"
def is_yarn(var): return var[0] == "YARN"
def is_troof(var): return var[0] == "TROOF"


#===================================
# Functions to_datatype() will convert the given value to a specific datatype, 
# references the tuple value
# AKA TYPECASTING
#===================================

def to_troof(v):

    vtype, val = v
    if vtype == "NOOB":
        return make_troof(False) #noob will return false
    if vtype == "TROOF":
        return v
    if vtype == "YARN":
        return make_troof(False if val == "" else True)  #empty string is FAIL else WIN
    if vtype == "NUMBR":
        return make_troof(False if val == 0 else True) # 0 false 1 true
    if vtype == "NUMBAR":
        return make_troof(False if val == 0.0 else True)
    raise RuntimeError(f"Cannot cast {v} to TROOF")

def to_numbar(v):

    vtype, val = v

    if vtype == "NUMBAR": return v
    if vtype == "NUMBR": return make_numbar(float(val))

    if vtype == "YARN": #this part will try to parse a YARN value to a NUMBAR. 
        try:
            return make_numbar(float(val))
        except:
            raise RuntimeError(f"Cannot cast YARN '{val}' to NUMBAR")
    if vtype == "TROOF":
        return make_numbar(1.0 if val else 0.0)
    if vtype == "NOOB":
        raise RuntimeError("Cannot implicitly cast NOOB to NUMBAR")
    raise RuntimeError("Invalid cast to NUMBAR")

def to_numbr(v):

    vtype, val = v

    if vtype == "NUMBR": return v
    if vtype == "NUMBAR": return make_numbr(int(val)) 
    if vtype == "YARN":
        try:
            if '.' in val: #check for decimal point
                return make_numbr(int(float(val)))
            else:
                return make_numbr(int(val))
        except:
            raise RuntimeError(f"Cannot cast YARN '{val}' to NUMBR")
        
    if vtype == "TROOF":
        return make_numbr(1 if val else 0)
    if vtype == "NOOB":
        raise RuntimeError("Cannot implicitly cast NOOB to NUMBR")
    raise RuntimeError("Invalid cast to NUMBR")

def to_yarn(v):

    vtype, val = v

    if vtype == "YARN": return v
    if vtype == "NUMBR": return make_yarn(str(val))

    if vtype == "NUMBAR":
        s = f"{val:.2f}".rstrip('0').rstrip('.') #:.2f given value is truncated to 2 decimal places
        return make_yarn(s)
    
    if vtype == "TROOF": return make_yarn("WIN" if val else "FAIL")

    if vtype == "NOOB":
        return make_yarn("")  
    raise RuntimeError("Invalid cast to YARN")

def maek_cast(v, target_type):

    if target_type == "NUMBR":
        return to_numbr(v)
    if target_type == "NUMBAR":
        return to_numbar(v)
    if target_type == "YARN":
        return to_yarn(v)
    if target_type == "TROOF":
        return to_troof(v)
    if target_type == "NOOB":
        return make_noob()
    raise RuntimeError(f"Unknown target type for MAEK: {target_type}")