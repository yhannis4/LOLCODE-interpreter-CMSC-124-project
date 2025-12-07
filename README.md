
# CMSC 124 Project - Lolcode Interpreter with GUI

A Python-based interpreter for the esoteric programming language LolCode, featuring a graphical user interface built with Tkinter.

## Features

- **LolCode Interpreter** 
	- Execute LolCode scripts with proper syntax parsing. This includes lexical, syntax, and semantics analyzers. In addition to this, the lexemes are identified from the tokens and displayed in the GUI, along with the symbol table.
    
- **Graphical Interface** - User-friendly Tkinter-based GUI
    
- **Output Console**: display of program output and errors, included in the GUI
    
- **File Management**: Open, edit, and run LolCode files directly from the GUI

## Prerequisites

- Python 3.8 or higher
    
- Tkinter (this is usually included with Python installations)
    

## Installation

1. Clone the repository:
    

bash

git clone https://github.com/Hoginandy/CMSC-124-Code-Contractors.git <folderName>
cd <folderName>


## Usage

### Running the GUI Application

bash

python lolcode_interpreter.py

### Basic Interface Components

1. **Menu Bar**: Open/Run a .lol file here
	
2. **Editor Panel**: Write or paste your LolCode here
    
3. **Output Panel**: View program output and errors
    
4. **Symbol Table Panel**: Monitor variable values during execution
	
5. **Lexemes Panel**: View the lexemes detected in the lolcode file

