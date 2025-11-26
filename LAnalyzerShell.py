"""
Code Contractors - S-2L
Centeno, Peter Jehmuel
Jamison, Leon Emmanuel O. 2023-15530
Prudencio, Yhannis Geosh

Final project for CMSC 124
This is a program that simulates a lexical analyzer by making a separate python file with a 
Token class containing the token type and the value which were used in the Lexer class to generate
an array of tokens by splitting the input and determining what kind of Token each one is.
"""

#import LAnalyzerTokenNLexer
from LAnalyzerTokenNLexer import Lexer
from LParser import Parser, Evaluator


# waits for the HAI statement to open a LOLCODE program
def openedCorrectly():
    while True:
        prompt = input("")
        if prompt.startswith("HAI"):
            parts = prompt.split()
            
            # parts contains HAI and the number, check if the number is <number><.><number>
            if len(parts) == 2 and parts[1].replace('.', '', 1).isdigit():
                print(f"[SYSTEM]: LOLCODE version {parts[1]} detected.\n")
                return True
            else:
                print("[ERROR]: Invalid or missing version number after HAI. Example: HAI 1.2")

        else:
            print("[ERROR] Unknown command. Program must start with 'HAI <verNum>'")




def main():
    # wait for HAI to open program, starts only when it's used (as long as may HAI and number, ok magstart)
    openedCorrectly()


    while True:
        cmd = input("[SYSTEM]: ")
        print(cmd)
        interpreted = Lexer(cmd)
        print()
        print("################ CREATED TOKENS ################")
        print(interpreted.createTokens())
        print("################################################")
        parsed = Parser(interpreted.createTokens())
        ast = parsed.parse()
        print()
        print("#################### PARSED ####################")
        print(ast)
        print("################################################")
        evaluator = Evaluator()
        result = evaluator.eval(ast)
        print()
        print("################## EVALUATED ##################")
        print(result)
        print("###############################################")
        print()

        if cmd == ("KTHXBYE"):
            break




if __name__ == "__main__":
    main()
