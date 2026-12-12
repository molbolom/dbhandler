

##########################################################################################
#
#   Help text portion of the code. 
#
##########################################################################################


from pathlib import Path
import pydoc

import sys
import os

import random

from delimitedstr import DelimitedStr,DISCARD_DELIMITERS,DISCARD_STRING,DISCARD_TAIL,DELIMITER_WITH_STRING
import pandas

from CLIUI import CLIUI
from commandtrie import CommandTrie,HAS_NO_ARG,HAS_ARG,HAS_OPT_ARG


class dbhandler:

    paths = [".", "/usr/share/dbhandler", "/usr/doc"]

    allowable_connections = { "csv": {"loaded":False, "lib":"csv_dbhandler"} }
    connections = {}

    @classmethod
    def __init__(self):
        self.ct = CommandTrie()
        self.cli = CLIUI(history_file = ".dbhandler_history")

        
        self.delm = DelimitedStr()

        self.delm.add("[", "]", DELIMITER_WITH_STRING)
        self.delm.add("[", "]")
        self.delm.add("\"", "\"")
        self.delm.add("'", "'")
        self.delm.add("#", "", DISCARD_STRING)

        self.ct.new(["quit"], self.endprogram, HAS_OPT_ARG)
        self.ct.new(["help"], self.helpme, HAS_OPT_ARG)
        self.ct.new(["print", "config"], self.print_config)
        self.ct.new(["connect"], self.set_connect, HAS_ARG)

    @classmethod
    def set_connect(self, argv):
        if len(argv) == 0:
            print("No connection set. Exiting")
            return

        A = argv[0].split(":")
        if len(A) == 2:
            conname = A[1]
            contype = A[0]
        else:
            contype = A[0]
            conname = f"{random.randint(1000,9999)}"

        if self.allowable_connections[contype]["loaded"] == False:
            # test and load backend here.
            exec(f"{contype}_dbhandler.init(self.ct)") # Load commands into ct. 
            # Just realized I forgot how I was going to implement this step.
                
            
    @classmethod
    def endprogram(self, argv):
        sys.exit()

    @classmethod
    def helpme(self, argv):
        print("Help was called")

    @classmethod
    def print_config(self):
        print("Allowable connections:")
        for acon in self.allowable_connections:
            if self.allowable_connections[acon]["loaded"] is False:
                print(f"       {acon}: Not loaded")
            else:
                print(f"       {acon}: Loaded")

    @classmethod
    def run(self):
        self.__init__()
        while True:
            A = self.cli.input()
            B = self.delm.split(A)

            self.ct.execute(B)


dbhandler.run()
