

import atexit
import readline
from pathlib import Path

class CLIUI:

    prompt = "input $ "
    historyrc = Path("~/.dbhandler_history").expanduser()

    commands = None
    delm = None
    
    @classmethod
    def init(cls):

        if not cls.historyrc.exists():
            try:
                readline.write_history_file(cls.historyrc)
            except OSError as exc:
                print(f"Warning: Running without history file. {exc}")
                cls.historyrc = ""

        try:
            readline.read_history_file(cls.historyrc)
        except OSError as exc:
            print(f"Warning: Can't open history file. {exc}")
            return
        atexit.register(cls.write_history)

    @classmethod
    def set_prompt(cls, argv):
        if len(argv) != 1:
            return
        elif argv[0][0] != "=":
            return

        np = argv[0].split("\"")
        if len(np) != 3 or np == "":
            return
        
        cls.prompt = np[1]

    @classmethod
    def run(cls):
        while True:
            S = cls.input()
            S = cls.delm.split(S)
            cls.commands.execute(S)

    @classmethod
    def write_history(cls):
        if cls.historyrc:
            readline.write_history_file(cls.historyrc)

    @classmethod
    def input(cls, prompt=""):
        if prompt != "":
            return input(prompt)
        else:
            return input(cls.prompt)


    @staticmethod
    def ynmessage(instr, anykey=False):
        yn = input(instr).strip().lower()

        if yn in ("n", "no"):
            return(False)
        return anykey or yn in ("y", "yes")

def print_config(argv):
    print(f"       prompt \"{CLIUI.prompt}\"")
    if argv in ("verbose", "v"):
        print("       Commands used:")
        print("           run")
        print("           set prompt")

def init(dbh):
    
    dbh.commands.new(["run"], CLIUI.run, dbh.commands.HAS_NO_ARG)
    dbh.commands.new(["set", "prompt"], CLIUI.set_prompt, dbh.commands.HAS_ARG)

    dbh.loads["CLIUI"]["config_helper"] = print_config

    CLIUI.commands = dbh.commands
    CLIUI.delm = dbh.delm

    CLIUI.init()
