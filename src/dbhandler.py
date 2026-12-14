

##########################################################################################
#
#   Help text portion of the code. 
#
##########################################################################################


from pathlib import Path
import pydoc

import sys
import os

from delimitedstr import DelimitedStr,DISCARD_DELIMITERS,DISCARD_STRING,DISCARD_TAIL,DELIMITER_WITH_STRING
import pandas
import importlib.util

#from commandtrie import CommandTrie,HAS_NO_ARG,HAS_ARG,HAS_OPT_ARG

# HAS_NO_ARG    = 0
# HAS_ARG       = 1
# HAS_OPT_ARG   = 2


class Node:
    __slots__ = ("children", "function", "flags")

    def __init__(cls):
        cls.children = {}
        cls.function = None
        cls.flags    = 0


class CommandTrie:
    HAS_NO_ARG  = 0
    HAS_ARG     = 1
    HAS_OPT_ARG = 2

    symbols = {}

    def __init__(cls):
        cls.root      = Node()
        cls.default   = None
        cls.errortrap = None

    def set_default(cls, function):
        cls.default = function

    def set_errortrap(cls, function):
        cls.errortrap = function

    def new(cls, keylist, function, flags = 0):

        for s in keylist:
            if (type(s) != str):
                return(False)

        node = cls.root

        for tok in keylist:
            node = node.children.setdefault(tok, Node())
        node.function = function
        node.flags = flags

        return(True)

    def execute(cls, keylist):
        node = cls.root
        best = None 
        used = 0
        
        oldkeylist = keylist
        keylist = []

        for a in oldkeylist:
            tlist = cls.has_symbol(a) 
            if tlist == []:
                keylist.append(a)
            else:
                for item in tlist:
                    keylist.append(item)

                
                
        for i,tok in enumerate(keylist):
            node = node.children.get(tok)
            if node is None:
                break
            if node.function is not None:
                best = node
                used = i+1

        if best is None:
            if cls.default is not None:
                cls.default(keylist)
            return

        args = keylist[used:]

        if (best.flags == cls.HAS_NO_ARG and args) or (best.flags == cls.HAS_ARG and not args):
            if cls.errortrap is not None:
                cls.errortrap(keylist)

            return

        if best.flags == cls.HAS_NO_ARG:
            best.function()
        else:
            best.function(args)

    def add_symbol(cls, vname, vsym):
        if vname[0] != "$" or vname == "$" or vname in cls.symbols:
            return
        if not vsym is list:
            return
        cls.symbols[vname] = vsym

    def has_symbol(cls, vname):
        if vname in cls.symbols:
            return(cls.symbols[vname])
        else:
            return([])


class dbhandler:

    paths = [Path("."), Path("~/.config/dbhandler"), Path("/usr/share/dbhandler")]

    loads = {}
    connections = {}

    helpers = {}
    config_helpers = {}

    @classmethod
    def __init__(cls):
        cls.commands = CommandTrie()
        
        cls.delm = DelimitedStr()

        cls.delm.add("[", "]", DELIMITER_WITH_STRING)
        cls.delm.add("[", "]")
        cls.delm.add("\"", "\"")
        cls.delm.add("'", "'")
        cls.delm.add("=", ";")
        cls.delm.add("#", "", DISCARD_STRING)

        cls.commands.new(["load"], cls.load_extern, cls.commands.HAS_OPT_ARG)
        cls.commands.new(["quit"], cls.endprogram, cls.commands.HAS_OPT_ARG)
        cls.commands.new(["help"], cls.helpme, cls.commands.HAS_OPT_ARG)
        cls.commands.new(["print", "config"], cls.print_config)
        cls.commands.new(["connect"], cls.set_connect, cls.commands.HAS_ARG)
        cls.commands.new(["set"], cls.add_variable, cls.commands.HAS_ARG)
        cls.commands.new(["print", "config"], cls.print_config, cls.commands.HAS_OPT_ARG)

    @classmethod
    def print_config(cls, argv):
        print("Loaded modules")
        for l in cls.loads:
            print(f"   :   {l}")
            if argv != []:
                arg = argv[0]
            else:
                arg = ""
            if cls.loads[l]["config_helper"]:
                cls.loads[l]["config_helper"](arg) #.print_config(arg)

    @classmethod
    def load_extern(cls, argv):

        if len(argv) < 1:
            return
        shortname = argv[0][argv[0].find("/")+1:]
        
        if len(argv) == 1:
            module_name = shortname   # module name will be the same as the file name.
        elif len(argv) == 2:
            module_name = argv[1]
        else:
            return

        if shortname in cls.loads:
            return

        check = False
        for p in cls.paths:
            loadfile = p.expanduser() / f"{argv[0]}.py" 
            if loadfile.is_file():
                check = True
                break
        if check == False:
            return

        loadfile = loadfile.expanduser().resolve()

        if not loadfile.is_file():
            raise FileNotFoundError(f"Module not found: {loadfile}")
        
        spec = importlib.util.spec_from_file_location(module_name, loadfile)
        if spec is None or spec.loader is None:
            raise ImportError(f"Unable to load spec for: {loadfile}")

        module = importlib.util.module_from_spec(spec)

        spec.loader.exec_module(module)
        cls.loads[shortname] = {"module":module, "helper":None, "config_helper":None}

        module.init(cls)

    @classmethod
    def add_variable(cls, argv):
        print("A : ", argv)
        if len(argv) != 2 or argv[1][0] != "=" or argv[1][-1] != ";":
            return

        keys = cls.delm.split(argv[1][1:-1])

        print(argv, ":", keys)

        
    @classmethod
    def set_connect(cls, argv):
        print("Nothing at the moment") 
            
    @classmethod
    def endprogram(cls, argv):
        sys.exit()

    @classmethod
    def helpme(cls, argv):

        check = False
        for file in cls.paths:
            file = file / "docs"
            if file.is_dir():
                if len(argv) == 1:
                    file = file / (argv[0] + ".txt")
                    if file.is_file():
                        check = True
                        break
                else:
                    file = file / "dbhandler.txt"
                    if file.is_file():
                        check = True
                        break

        if check == False:
            print("Can't read help file.")
            return

        pydoc.pager(file.read_text())


    @classmethod
    def read_file(cls, filename):
        try:
            with open(filename, "r") as F:
                lines = F.readlines()
        except OSError as exc:
            printf(f"Error: Can't read script. {exc}")
            return

        for l in lines:
            argv = cls.delm.split(l.rstrip("\n"))
            if argv != []:
                cls.commands.execute(argv)


dbhandler.__init__()

dbhandler.read_file("scripts/testme.dbh")


