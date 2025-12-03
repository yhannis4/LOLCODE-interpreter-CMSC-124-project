from LNodes import *


class Symbol:
    def __init__(self, name, category, value, scope_name):
        self.name = name
        self.category = category  # LOLCODE type
        self.value = value        # stored runtime value
        self.scope_name = scope_name

    def __repr__(self):
        return f"{self.name}, {self.category}, {self.value}, {self.scope_name}"


class SymbolTable:
    def __init__(self, scope_name="global", parent=None):
        self.symbols = {}
        self.functions = {}
        self.scope_name = scope_name
        self.parent = parent

    def define(self, name, category, value, scope_name):
        if name in self.symbols:
            raise Exception(f"Redeclaration of symbol '{name}'")
        self.symbols[name] = Symbol(name, category, value, scope_name)

    def define_function(self, name, params, value):
        if name in self.functions:
            raise Exception(f"Redeclaration of function '{name}'")
        self.functions[name] = Function(name, params, value)

    def lookup(self, name):
        if name in self.symbols:
            return self.symbols[name]
        if self.parent:
            return self.parent.lookup(name)
        return None
    
    def lookup_function(self, name):
        if name in self.functions:
            return self.functions[name]
        if self.parent:
            return self.parent.lookup_function(name)
        return None
    
    def __repr__(self):
        items = []
        for i, sym in self.symbols.items():
            # use repr(sym.value) so strings show quotes clearly
            items.append(f"'{i}': ({sym.category}, {repr(sym.value)}, scope={sym.scope_name})")
        funcs = ", ".join(list(self.functions.keys()))
        return f"Scope: {self.scope_name}\nSymbols: {{{', '.join(items)}}}\nFunctions: [{funcs}]"



class EvalError(Exception):
    pass



# EVALUATOR

class Evaluator:
    def __init__(self, symbol_table, input_callback=None):
        self.symbol_table = symbol_table
        self.input_callback = input_callback or (lambda name: input())
        self.it_value = "NOOB"  # Store the last function return value


    
    # Type helper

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


    def _num(self, val):
        """Coerce value into a number. NOOB → 0."""
        if val is None or val == "NOOB":
            return 0

        if isinstance(val, (int, float)):
            return val

        if isinstance(val, str):
            try:
                return float(val) if "." in val else int(val)
            except:
                return 0

        return 0


    def _bool(self, val):
        """Coerce value into boolean. NOOB → FAIL."""
        if val in (None, "NOOB"):
            return False
        return True if val == "WIN" else False


    def _troof(self, b):
        return "WIN" if b else "FAIL"


    # Numeric Operators

    def _numeric_op(self, left, right, op):
        l = self._num(left)
        r = self._num(right)

        if op == "SUM OF": return l + r
        if op == "DIFF OF": return l - r
        if op == "PRODUKT OF": return l * r

        if op == "QUOSHUNT OF":
            if r == 0:
                return "FAIL"
            return l / r

        if op == "MOD OF":
            if r == 0:
                return "FAIL"
            return l % r

        if op == "BIGGR OF": return max(l, r)
        if op == "SMALLR OF": return min(l, r)

        raise EvalError(f"Unknown numeric operator {op}")






    def eval(self, node):
        if node is None:
            return None


        #Arbitrary nodes for HAI and KTHXBYE
        if isinstance(node, ProgramStartNode): return None
        if isinstance(node, ProgramEndNode): return None


        # Literals
        if isinstance(node, NumberNode):
            return self._num(node.token.value)

        if isinstance(node, YarnNode):
            return node.token.value[1:-1]

        if isinstance(node, TroofNode):
            return node.token.value


        # Identifier
        if isinstance(node, IdentifierNode):
            name = node.token.value
            
            # Special variable IT stores last function return value
            if name.upper() == "IT":
                return self.it_value
            
            sym = self.symbol_table.lookup(name)

            if sym is None or sym.value is None:
                return "NOOB"

            return sym.value


        # Visible
        if isinstance(node, VisibleNode):
            val = self.eval(node.expr_node)

            # print to GUI output (stdout redirected)
            if val not in (None, "NOOB"):
                print(val)
            else:
                print("")

            return val


        # Wazzup
        if isinstance(node, WazzupNode):
            for decl in node.declarations:
                self.eval(decl)
            return None


        # Gimmeh — through popup gawa ng tkintr, greedy nagsostop if you as for input
        if isinstance(node, GimmehNode):
            name = node.identifier_tok.value
            raw = self.input_callback(name)

            if raw is None:
                raw = ""

            raw = raw.strip()

            # Determine type
            ty = "YARN"
            val = raw

            # TROOF?
            if raw.upper() in ("WIN", "FAIL"):
                val = raw.upper()
                ty = "TROOF"

            # NUMBR?
            elif raw.isdigit() or (raw.startswith("-") and raw[1:].isdigit()):
                val = int(raw)
                ty = "NUMBR"

            # NUMBAR?
            else:
                try:
                    val = float(raw)
                    ty = "NUMBAR"
                except:
                    val = raw
                    ty = "YARN"

            sym = self.symbol_table.lookup(name)
            if sym is None:
                raise EvalError(f"Variable '{name}' not declared before GIMMEH")

            sym.value = val
            sym.category = ty

            return val


        #Declaration
        if isinstance(node, DeclarationNode):
            name = node.identifier_tok.value
            val = self.eval(node.init_expr) if node.init_expr else "NOOB"

            category = self._get_type(val)
            scope_name = self.symbol_table.scope_name
            self.symbol_table.define(name, category, val, scope_name)

            return val


        # Assignment
        if isinstance(node, AssignmentNode):
            name = node.identifier_tok.value
            val = self.eval(node.value_expr)

            sym = self.symbol_table.lookup(name)
            sym.value = val
            sym.category = self._get_type(val)

            return val


        # Multi Operand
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
                txt = ""
                for o in node.operands:
                    v = self.eval(o)
                    if v in (None, "NOOB"):
                        v = ""
                    txt += str(v)
                return txt



        #Binary operations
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
        
        if isinstance(node, WazzupBlockNode):
            # Execute all statements in the WAZZUP block
            result = None
            for stmt in node.body:
                result = self.eval(stmt)
            return result

        if isinstance(node, FunctionDefNode):
            # Register function in symbol table
            name = node.name_tok.value
            params = [p.value for p in node.params]
            self.symbol_table.define_function(name, params, node.body)
            return None

        if isinstance(node, FunctionCallNode):
            name = node.name_tok.value
            func = self.symbol_table.lookup_function(name)

            if not func:
                raise EvalError(f"Function '{name}' not defined")

            # Check argument count
            if len(node.args) != len(func.params):
                raise EvalError(
                    f"Function '{name}' expects {len(func.params)} arguments, "
                    f"got {len(node.args)}"
                )

            # Evaluate arguments
            arg_values = [self.eval(arg) for arg in node.args]

            # DEBUG: inspect node.args and arg_values
            print("[DEBUG] Calling function:", name)
            print("[DEBUG] func.params:", func.params)
            print("[DEBUG] arg nodes:", node.args)
            print("[DEBUG] arg_values:", arg_values)

            # Create new scope for function
            func_scope = SymbolTable(scope_name=name, parent=self.symbol_table)

            # Bind parameters to arguments
            for param_name, arg_value in zip(func.params, arg_values):
                param_type = self._get_type(arg_value)
                func_scope.define(param_name, param_type, arg_value, func_scope.scope_name)

            # Execute function body with new scope
            old_table = self.symbol_table
            self.symbol_table = func_scope

            print(self.symbol_table)
            print("DEBUG TEST\nDEBUG TEST\n")

            result = None
            try:
                for stmt in func.body:
                    print(stmt)
                    self.eval(stmt)
            except ReturnException as ret:
                result = ret.value
            finally:
                self.symbol_table = old_table

            # Store result in IT variable
            self.it_value = result if result is not None else "NOOB"
            
            return result

        if isinstance(node, ReturnNode):
            value = self.eval(node.expr)
            raise ReturnException(value)


        #If all else fails, raise unknown
        raise EvalError("Unknown node type")

