

import atexit
import readline
from pathlib import Path

class CLIUI:

    prompt = "input $ "

    def __init__(self, history_file="", history_dir="", prompt = "input $"):
        self.historyrc = None

        if not history_file:
            print("History will be for the current running instance.")
            return

        base = Path(history_dir) if history_dir else Path.home()
        self.historyrc = base / history_file

        try:
            readline.read_history_file(self.historyrc)
        except FileNotFoundError:
            pass

        atexit.register(self.write_history)

    def write_history(self):
        if self.historyrc is not None:
            readline.write_history_file(self.historyrc)

    def input(self, prompt=""):
        if prompt != "":
            return input(prompt)
        else:
            return input(self.prompt)


    @staticmethod
    def ynmessage(instr, anykey=False):
        yn = input(instr).strip().lower()

        if yn in ("n", "no"):
            return(False)
        return anykey or yn in ("y", "yes")
