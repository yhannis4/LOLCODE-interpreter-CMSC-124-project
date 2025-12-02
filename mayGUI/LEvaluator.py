from LNodes import *


class Symbol:
    def __init__(self, name, category, value):
        self.name = name
        self.category = category  # LOLCODE type
        self.value = value        # stored runtime value

    def __repr__(self):
        return f"{self.name}, {self.category}, {self.value}"


class SymbolTable:
    def __init__(self):
        self.symbols = {}

    def define(self, name, category, value):
        if name in self.symbols:
            raise Exception(f"Redeclaration of symbol '{name}'")
        self.symbols[name] = Symbol(name, category, value)

    def lookup(self, name):
        return self.symbols.get(name, None)


# Errors

class EvalError(Exception):
    pass


class Evaluator:
    def __init__(self, symbol_table):
        self.symbol_table = symbol_table

    # type detection
    # NOOB is the 'null' equivalent
    def _get_type(self, value):
        if value is None or value == "NOOB":
            return "NOOB"
        if value in ("WIN", "FAIL"):
            return "TROOF"
        if isinstance(value, int):
            return "NUMBR"
        if isinstance(value, float):
            return "NUMBAR"
        if isinstance(value, str):
            return "YARN"
        return "NOOB"


    # if noob is used in numbers, it's 0
    def _num(self, val):
        if val is None or val == "NOOB":
            return 0
        if isinstance(val, (int, float)):
            return val
        if isinstance(val, str) and val.replace(".", "", 1).isdigit():
            return float(val) if "." in val else int(val)
        return 0  # fallback for invalid numeric strings

    # in boolean, NOOB is fail
    def _bool(self, val):
        if val in (None, "NOOB"):
            return False
        return True if val == "WIN" else False

    def _troof(self, b):
        return "WIN" if b else "FAIL"


    # in arithmetic, it's also 0
    def _numeric_op(self, left, right, op):
        l = self._num(left)
        r = self._num(right)

        if op == "SUM OF": return l + r
        if op == "DIFF OF": return l - r
        if op == "PRODUKT OF": return l * r

        if op == "QUOSHUNT OF":
            if r == 0:
                return "FAIL"  # OR error — your choice
            return l / r

        if op == "MOD OF":
            if r == 0:
                return "FAIL"
            return l % r

        if op == "BIGGR OF": return max(l, r)
        if op == "SMALLR OF": return min(l, r)

        raise EvalError(f"Unknown numeric operator {op}")


#MAIN

    def eval(self, node):
        if node is None:
            return None

    #programstart and programend are simply used to distinguish HAI and KTHXBYE, 
    #constraint is loosened, simply like an fyi
        if isinstance(node, ProgramStartNode): return None
        if isinstance(node, ProgramEndNode): return None


#Literals
        if isinstance(node, NumberNode):
            return self._num(node.token.value)

        if isinstance(node, YarnNode):
            return node.token.value[1:-1]

        if isinstance(node, TroofNode):
            return node.token.value


        #Idenfitiers
        if isinstance(node, IdentifierNode):
            name = node.token.value
            symbol = self.symbol_table.lookup(name)

            if symbol is None:
                # Undeclared variable would be treated as NOOB
                return "NOOB"

            if symbol.value is None:
                return "NOOB"

            return symbol.value

        # Visible
        if isinstance(node, VisibleNode):
            val = self.eval(node.expr_node)
            if val not in (None, "NOOB"):
                print(val)
            else:
                print("")  # print nothing for NOOB
            return val


        # WAZZUP node: run declarations in order
        if isinstance(node, WazzupNode):
            result = None
            for decl in node.declarations:
                result = self.eval(decl)
            return result


        # Gimmeh
        if isinstance(node, GimmehNode):
            name = node.identifier_tok.value

            raw = self.input_callback(name)

            # Try to determine the correct type
            val = raw
            ty = "YARN"

            # TROOF?
            if raw.upper() in ("WIN", "FAIL"):
                val = raw.upper()
                ty = "TROOF"

            # NUMBR (int)?
            elif raw.isdigit() or (raw.startswith("-") and raw[1:].isdigit()):
                val = int(raw)
                ty = "NUMBR"

            # NUMBAR (float)?
            else:
                try:
                    f = float(raw)
                    val = f
                    ty = "NUMBAR"
                except:
                    ty = "YARN"

            symbol = self.symbol_table.lookup(name)
            if not symbol:
                raise EvalError(f"Variable '{name}' not declared")

            symbol.value = val
            symbol.category = ty

            return val




        # Declaration
        if isinstance(node, DeclarationNode):
            name = node.identifier_tok.value
            val = self.eval(node.init_expr) if node.init_expr else "NOOB"

            symbol = self.symbol_table.lookup(name)
            symbol.value = val
            symbol.category = self._get_type(val)

            return val

        # Assignment
        if isinstance(node, AssignmentNode):
            name = node.identifier_tok.value
            val = self.eval(node.value_expr)

            symbol = self.symbol_table.lookup(name)
            symbol.value = val
            symbol.category = self._get_type(val)

            return val

        # Multi-operand: ANY OF / ALL OF / SMOOSH
        if isinstance(node, SmooshNode):
            op = node.op_token.value

            if op == "ANY OF":
                for o in node.operands:
                    if self._bool(self.eval(o)):
                        return "WIN"
                return "FAIL"

            if op == "ALL OF":
                for o in node.operands:
                    if not self._bool(self.eval(o)):
                        return "FAIL"
                return "WIN"

            if op == "SMOOSH":
                out = ""
                for o in node.operands:
                    v = self.eval(o)
                    if v in (None, "NOOB"):
                        v = ""
                    out += str(v)
                return out

        # Binary operators
        if isinstance(node, BinOpNode):
            op = node.op_token.value

            left = self.eval(node.left_node) if node.left_node else None
            right = self.eval(node.right_node)

            # Unary NOT
            if op == "NOT":
                return self._troof(not self._bool(right))

            # Boolean comparisons
            if op == "BOTH SAEM":
                return self._troof(left == right)
            if op == "DIFFRINT":
                return self._troof(left != right)

            # Boolean binary ops
            if op == "BOTH OF":
                return self._troof(self._bool(left) and self._bool(right))
            if op == "EITHER OF":
                return self._troof(self._bool(left) or self._bool(right))
            if op == "WON OF":
                return self._troof(self._bool(left) ^ self._bool(right))

            # Numeric ops
            return self._numeric_op(left, right, op)

        raise EvalError("Unknown node type")
