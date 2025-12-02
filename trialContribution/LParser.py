import LAnalyzerTokenNLexer as lx

# Node classes for AST 
# (I added more nodes for the keywords, dagdag lang dun sa math operations and stuff)

# Progstart and end nodes are pretty arbitrary, I just want them to not be recognized as errors 
# when parsing


class ProgramStartNode:
    def __init__(self, keyword_tok, version_tok):
        self.keyword_tok = keyword_tok
        self.version_tok = version_tok

    def __repr__(self):
        return f"[PROGRAM_START version={self.version_tok.value}]"


class ProgramEndNode:
    def __init__(self, keyword_tok):
        self.keyword_tok = keyword_tok

    def __repr__(self):
        return "[PROGRAM_END]"


# class nodes for literals, 

class NumberNode:
    def __init__(self, token):
        self.token = token

    def __repr__(self):
        return f"{self.token.value}"


class YarnNode:
    def __init__(self, token):
        self.token = token

    def __repr__(self):
        return f"{self.token.value}"


class TroofNode:
    def __init__(self, token):
        self.token = token

    def __repr__(self):
        return f"{self.token.value}"


class IdentifierNode:
    def __init__(self, token):
        self.token = token

    def __repr__(self):
        return f"{self.token.value}"


# For symbol table

class Symbol:
    def __init__(self, name, category, value, scope_name):
        self.name = name
        self.category = category
        self.value = value
        self.scope = scope_name

    def __repr__(self):
        return f"{self.name}, {self.category}, {self.value}, {self.scope}"


class SymbolTable:
    def __init__(self, scope_name = "Global", parent=None):
        self.symbols = {}
        self.functions = {}
        self.scope_name = scope_name
        self.parent = parent

    def define(self, name, category, value, scope):
        if name in self.symbols:
            raise Exception(f"Redeclaration of symbol '{name}'")
        self.symbols[name] = Symbol(name, category, value, scope)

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
        return f"Symbols: {self.symbols}\nFunctions: {list(self.functions.keys())}"


# For functions

class FunctionDefNode:
    def __init__(self, keyword_tok, name_tok, params, body):
        self.keyword_tok = keyword_tok
        self.name_tok = name_tok
        self.params = params  # list of parameter name tokens
        self.body = body  # list of statement nodes

    def __repr__(self):
        param_names = [p.value for p in self.params]
        return f"[FUNC_DEF {self.name_tok.value}({', '.join(param_names)})]"


class FunctionCallNode:
    def __init__(self, keyword_tok, name_tok, args):
        self.keyword_tok = keyword_tok
        self.name_tok = name_tok
        self.args = args  # list of expression nodes

    def __repr__(self):
        return f"[FUNC_CALL {self.name_tok.value}({len(self.args)} args)]"


class ReturnNode:
    def __init__(self, keyword_tok, expr):
        self.keyword_tok = keyword_tok
        self.expr = expr

    def __repr__(self):
        return f"[RETURN {self.expr}]"


class Function:
    def __init__(self, name, params, body):
        self.name = name
        self.params = params
        self.body = body

    def __repr__(self):
        return f"Function({self.name}, params={self.params})"


class ReturnException(Exception):
    def __init__(self, value):
        self.value = value
    

# nodes for operations

# for operations like SUM OF x AN y
class BinOpNode:
    def __init__(self, op_token, left_node, an_token, right_node):
        self.op_token = op_token
        self.left_node = left_node
        self.an_token = an_token
        self.right_node = right_node

    def __repr__(self):
        return f"[{self.op_token.value}, {self.left_node}, {self.an_token.value if self.an_token else None}, {self.right_node}]"

# for ANY OF, ALL OF, SMOOSH, a node for multi operand operators
class SmooshNode:
    def __init__(self, op_token, operands):
        self.op_token = op_token
        self.operands = operands    #list of expressions 
    def __repr__(self):
        return f"[{self.op_token.value} {', '.join(map(str, self.operands))}]"

# for VISIBLE 
class VisibleNode:
    def __init__(self, keyword_tok, expr_node):
        self.keyword_tok = keyword_tok
        self.expr_node = expr_node
    def __repr__(self):
        return f"[VISIBLE {self.expr_node}]"

# for GIMMEH, 
class GimmehNode:
    def __init__(self, keyword_tok, identifier_tok):
        self.keyword_tok = keyword_tok
        self.identifier_tok = identifier_tok
    def __repr__(self):
        return f"[GIMMEH {self.identifier_tok.value}]"


# for I HAS A var  
class DeclarationNode:
    def __init__(self, keyword_tok, identifier_tok, init_expr=None):
        self.keyword_tok = keyword_tok
        self.identifier_tok = identifier_tok
        self.init_expr = init_expr
    def __repr__(self):
        return f"[DECL {self.identifier_tok.value} ITZ {self.init_expr}]"

# for R
class AssignmentNode:
    def __init__(self, identifier_tok, value_expr):
        self.identifier_tok = identifier_tok
        self.value_expr = value_expr
    def __repr__(self):
        return f"[ASSIGN {self.identifier_tok.value} R {self.value_expr}]"

# Error
class ParserError(Exception): pass
class EvalError(Exception): pass



# Parser

class Parser:
    def __init__(self, tokens, symbol_table):
        self.tokens = tokens
        self.token_idx = -1
        self.current_token = None
        self.symbol_table = symbol_table
        self.advance()

    # move through token list
    def advance(self):
        self.token_idx += 1
        self.current_token = (
            self.tokens[self.token_idx] if self.token_idx < len(self.tokens) else None
        )
        return self.current_token


    #every line is a statement
    def parse(self):
        return self.statement()

    # we check what is in our line e.g. HAI, KTHXBYE...
    def statement(self):
        tok = self.current_token

        if tok is None:
            return None

        # HAI
        if tok.tokenType == lx.LC_KEYWORD and tok.value == "HAI":
            keyword_tok = tok
            self.advance()

            if not self.current_token or self.current_token.tokenType not in (
                lx.LC_NUMBR_LIT, lx.LC_NUMBAR_LIT
            ):
                raise ParserError("Expected version number after HAI")

            version_tok = self.current_token
            self.advance()
            return ProgramStartNode(keyword_tok, version_tok)

        # KTHXBYE
        if tok.tokenType == lx.LC_KEYWORD and tok.value == "KTHXBYE":
            keyword_tok = tok
            self.advance()
            return ProgramEndNode(keyword_tok)

        # GIMMEH
        if tok.tokenType == lx.LC_KEYWORD and tok.value == "GIMMEH":
            keyword_tok = tok
            self.advance()

            if not self.current_token or self.current_token.tokenType != lx.LC_IDENTIFIER:
                raise ParserError("Expected identifier after GIMMEH")

            identifier_tok = self.current_token
            self.advance()
            return GimmehNode(keyword_tok, identifier_tok)

        # VISIBLE
        if tok.tokenType == lx.LC_KEYWORD and tok.value == "VISIBLE":
            keyword_tok = tok
            self.advance()
            expr = self.expr()
            return VisibleNode(keyword_tok, expr)

        # I HAS A
        if tok.tokenType == lx.LC_KEYWORD and tok.value == "I HAS A":
            keyword_tok = tok
            self.advance()

            if not self.current_token or self.current_token.tokenType != lx.LC_IDENTIFIER:
                raise ParserError("Expected identifier after I HAS A")

            identifier_tok = self.current_token
            self.advance()

            init_expr = None
            if self.current_token and self.current_token.value == "ITZ":
                self.advance()
                init_expr = self.expr()

            return DeclarationNode(keyword_tok, identifier_tok, init_expr)

        # Assignment
        if tok.tokenType == lx.LC_IDENTIFIER:
            identifier_tok = tok
            self.advance()

            if self.current_token and self.current_token.value == "R":
                self.advance()
                expr = self.expr()
                return AssignmentNode(identifier_tok, expr)

            return IdentifierNode(identifier_tok)

        # Expression
        return self.expr()

    # now can also handle multi operand operators
    def expr(self):
        tok = self.current_token
        if tok is None:
            return None

        op = tok.value.upper()

        # ANY OF, ALL OF, SMOOSH
        if op in ("ANY OF", "ALL OF", "SMOOSH"):
            op_tok = tok
            self.advance()

            operands = [self.expr()]

            while self.current_token and self.current_token.value == "AN":
                self.advance()
                operands.append(self.expr())

            if self.current_token and self.current_token.value == "MKAY":
                self.advance()

            return SmooshNode(op_tok, operands)

        # Unary NOT
        if op == "NOT":
            op_tok = tok
            self.advance()
            right = self.expr()
            return BinOpNode(op_tok, None, None, right)

        # Binary operators
        if tok.tokenType == lx.LC_OPERATOR:
            op_tok = tok
            self.advance()

            left = self.expr()

            if not self.current_token or self.current_token.value != "AN":
                raise ParserError(f"Expected AN after {op_tok.value}")

            an_tok = self.current_token
            self.advance()

            right = self.expr()
            return BinOpNode(op_tok, left, an_tok, right)

        # Literal numbers
        if tok.tokenType in (lx.LC_NUMBR_LIT, lx.LC_NUMBAR_LIT):
            self.advance()
            return NumberNode(tok)

        # TROOF literal
        if tok.tokenType == lx.LC_TROOF_LIT:
            self.advance()
            return TroofNode(tok)

        # YARN literal
        if tok.tokenType == lx.LC_YARN_LIT:
            self.advance()
            return YarnNode(tok)

        # Identifier
        if tok.tokenType == lx.LC_IDENTIFIER:
            self.advance()
            return IdentifierNode(tok)

        # HOW IZ I
        if tok.tokenType == lx.LC_KEYWORD and tok.value == "HOW IZ I":
            return self.function_def()

        # I IZ
        if tok.tokenType == lx.LC_KEYWORD and tok.value == "I IZ":
            return self.function_call()

        # FOUND YR
        if tok.tokenType == lx.LC_KEYWORD and tok.value == "FOUND YR":
            keyword_tok = tok
            self.advance()
            expr = self.expr()
            return ReturnNode(keyword_tok, expr)

        raise ParserError(f"Unexpected token {tok.value}")

    def function_def(self):
        keyword_tok = self.current_token
        self.advance()

        # Get function name
        if not self.current_token or self.current_token.tokenType != lx.LC_IDENTIFIER:
            raise ParserError("Expected function name after HOW IZ I")

        name_tok = self.current_token
        self.advance()

        # Parse parameters
        params = []
        while self.current_token and self.current_token.value == "YR":
            self.advance()
            if not self.current_token or self.current_token.tokenType != lx.LC_IDENTIFIER:
                raise ParserError("Expected parameter name after YR")

            params.append(self.current_token)
            self.advance()

            # Check for AN (between parameters)
            if self.current_token and self.current_token.value == "AN":
                self.advance()

        return FunctionDefNode(keyword_tok, name_tok, params, [])

    def function_call(self):
        keyword_tok = self.current_token
        self.advance()

        # Get function name
        if not self.current_token or self.current_token.tokenType != lx.LC_IDENTIFIER:
            raise ParserError("Expected function name after I IZ")

        name_tok = self.current_token
        self.advance()

        # Parse arguments
        args = []
        while self.current_token and self.current_token.value == "YR":
            self.advance()
            args.append(self.expr())

            # Check for AN (between arguments)
            if self.current_token and self.current_token.value == "AN":
                self.advance()

        # Expect MKAY at the end
        if self.current_token and self.current_token.value == "MKAY":
            self.advance()

        return FunctionCallNode(keyword_tok, name_tok, args)


# Evaluator

class Evaluator:

    def __init__(self, symbol_table):
        self.symbol_table = symbol_table

    def _get_type(self, value):
        if value is None:
            return "NOOB"
        elif value in ("WIN", "FAIL"):
            return "TROOF"
        elif isinstance(value, int):
            return "NUMBR"
        elif isinstance(value, float):
            return "NUMBAR"
        elif isinstance(value, str):
            return "YARN"
        else:
            return "NOOB"

    def _num(self, token_value):
        return float(token_value) if "." in token_value else int(token_value)

    def _bool(self, val):
        return True if val == "WIN" else False

    def _troof(self, b):
        return "WIN" if b else "FAIL"

    def _numeric_op(self, left, right, op):
        both_int = isinstance(left, int) and isinstance(right, int)

        if op == "SUM OF":
            return left + right if both_int else float(left) + float(right)

        if op == "DIFF OF":
            return left - right if both_int else float(left) - float(right)

        if op == "PRODUKT OF":
            return left * right if both_int else float(left) * float(right)

        if op == "QUOSHUNT OF":
            if right == 0:
                raise EvalError("Division by zero")
            if both_int and left % right == 0:
                return left // right
            return float(left) / float(right)

        if op == "MOD OF":
            if right == 0:
                raise EvalError("Modulo by zero")
            return left % right if both_int else float(left) % float(right)

        if op == "BIGGR OF":
            return max(left, right)

        if op == "SMALLR OF":
            return min(left, right)

        raise EvalError(f"Unknown numeric operator {op}")

    def eval(self, node):
        if node is None:
            return None

        if isinstance(node, ProgramStartNode): return None
        if isinstance(node, ProgramEndNode): return None

        if isinstance(node, NumberNode):
            return self._num(node.token.value)

        if isinstance(node, TroofNode):
            return node.token.value

        if isinstance(node, YarnNode):
            val = node.token.value
            return val[1:-1]

        if isinstance(node, IdentifierNode):
            name = node.token.value
            symbol = self.symbol_table.lookup(name)
            if not symbol:
                return None
            return symbol.value

        if isinstance(node, VisibleNode):
            value = self.eval(node.expr_node)
            print(value)
            return value

        if isinstance(node, GimmehNode):
            name = node.identifier_tok.value
            inp = input()
            symbol = self.symbol_table.lookup(name)
            symbol.value = inp
            symbol.category = "YARN"
            return inp

        if isinstance(node, DeclarationNode):
            name = node.identifier_tok.value
            val = self.eval(node.init_expr) if node.init_expr else None
            category = self._get_type(val)
            scope_name = self.symbol_table.scope_name

            self.symbol_table.define(name, category, val, scope_name)

            return val

        if isinstance(node, AssignmentNode):
            name = node.identifier_tok.value
            val = self.eval(node.value_expr)
            symbol = self.symbol_table.lookup(name)
            if not symbol:
                return "Variable not found!"
            symbol.value = val
            symbol.category = self._get_type(val)
            return symbol.value

        # ANY OF, ALL OF, SMOOSH
        if isinstance(node, SmooshNode):
            op = node.op_token.value.upper()

            if op == "ANY OF":
                for operand in node.operands:
                    if self._bool(self.eval(operand)):
                        return "WIN"
                return "FAIL"

            if op == "ALL OF":
                for operand in node.operands:
                    if not self._bool(self.eval(operand)):
                        return "FAIL"
                return "WIN"

            # SMOOSH
            return "".join("" if (v := self.eval(x)) is None else str(v)
                           for x in node.operands)

        # Binary
        if isinstance(node, BinOpNode):
            op = node.op_token.value.upper()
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

            # Boolean binary operators
            if op == "BOTH OF":
                return self._troof(self._bool(left) and self._bool(right))
            if op == "EITHER OF":
                return self._troof(self._bool(left) or self._bool(right))
            if op == "WON OF":
                return self._troof(self._bool(left) ^ self._bool(right))

            # Arithmetic operators
            return self._numeric_op(left, right, op)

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

            # Create new scope for function
            func_scope = SymbolTable(scope_name=name, parent=self.symbol_table)

            # Bind parameters to arguments
            for param_name, arg_value in zip(func.params, arg_values):
                param_type = self._get_type(arg_value)
                func_scope.define(param_name, param_type, arg_value, name)

            # Execute function body with new scope
            old_table = self.symbol_table
            self.symbol_table = func_scope

            print(self.symbol_table)

            result = None
            try:
                for stmt in func.body:
                    self.eval(stmt)
            except ReturnException as ret:
                result = ret.value
            finally:
                self.symbol_table = old_table

            return result

        if isinstance(node, ReturnNode):
            value = self.eval(node.expr)
            raise ReturnException(value)

        raise EvalError("Unknown node type")
