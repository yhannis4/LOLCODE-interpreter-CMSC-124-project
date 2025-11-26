import LAnalyzerTokenNLexer as lx


class NumberNode:
    def __init__(self, token):
        self.token = token

    def __repr__(self):
        return f"{self.token}"


class BinOpNode:
    def __init__(self, op_token, left_node, an_token, right_node):
        self.op_token = op_token
        self.left_node = left_node
        self.an_token = an_token
        self.right_node = right_node

    # Structure: <OPERATOR> <OPERAND1> <AN> <OPERAND2>
    def __repr__(self):
        return f"[{self.op_token}, {self.left_node}, {self.an_token}, {self.right_node}]"


class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.token_idx = -1
        self.advance()

    # Get the next token
    def advance(self):
        self.token_idx += 1
        if self.token_idx < len(self.tokens):
            self.current_token = self.tokens[self.token_idx]
        else:
            self.current_token = None
        return self.current_token

    # Begin parsing
    def parse(self):
        return self.expr()

    # If number
    def factor(self):
        token = self.current_token

        if token.tokenType in (lx.LC_NUMBR_LIT, lx.LC_NUMBAR_LIT):
            self.advance()
            return NumberNode(token)

    def expr(self):
        token = self.current_token

        # If token is operator, operator -> left node -> an -> right node
        if token.tokenType == lx.LC_OPERATOR and token is not None:
            op_token = token
            self.advance()
            left = self.expr()

            if self.current_token.tokenType != lx.LC_KEYWORD or self.current_token.value != "AN":
                return

            an_token = self.current_token

            self.advance()
            right = self.expr()

            return BinOpNode(op_token, left, an_token, right)

        return self.factor()


class Evaluator:
    def eval(self, node):
        # Make sure to get the numerical value of the token
        if isinstance(node, NumberNode):
            value = node.token.value
            if node.token.tokenType == lx.LC_NUMBR_LIT:
                return int(value)
            return float(value)

        if isinstance(node, BinOpNode):
            left = self.eval(node.left_node)
            right = self.eval(node.right_node)

            match node.op_token.value:
                case "SUM OF":
                    return left + right
                case "DIFF OF":
                    return left - right
                case "PRODUKT OF":
                    return left * right
                case "QUOSHUNT OF":
                    return left / right
                case "MOD OF":
                    return left % right
                case "BIGGR OF":
                    if left >= right:
                        return left
                    else:
                        return right
                case "SMALLR OF":
                    if left <= right:
                        return left
                    else:
                        return right
