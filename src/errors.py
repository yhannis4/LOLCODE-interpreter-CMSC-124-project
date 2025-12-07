"""
Custom exceptions for the LOLCode interpreter.
"""

class EvalError(Exception): #to raise an exception classified as EvalError
    pass

class FunctionReturn(Exception):

    def __init__(self, value):
        super().__init__("FunctionReturn") #calls __init__ of exception, to print "FunctionReturn"
        self.value = value #use this to return the value when function terminates/returns

class SwitchBreak(Exception):
    #break when in switch
    pass