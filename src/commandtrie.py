

HAS_NO_ARG    = 0
HAS_ARG       = 1
HAS_OPT_ARG   = 2


class Node:
    __slots__ = ("children", "function", "flags")

    def __init__(self):
        self.children = {}
        self.function = None
        self.flags    = HAS_NO_ARG


class CommandTrie:
    def __init__(self):
        self.root      = Node()
        self.default   = None
        self.errortrap = None

    def set_default(self, function):
        self.default = function

    def set_errortrap(self, function):
        self.errortrap = function

    def new(self, keylist, function, flags = HAS_NO_ARG):

        for s in keylist:
            if (type(s) != str):
                return(False)

        node = self.root

        for tok in keylist:
            node = node.children.setdefault(tok, Node())
        node.function = function
        node.flags = flags

        return(True)

    def execute(self, keylist):
        node = self.root
        best = None 
        used = 0

        for i,tok in enumerate(keylist):
            node = node.children.get(tok)
            if node is None:
                break
            if node.function is not None:
                best = node
                used = i+1

        if best is None:
            if self.default is not None:
                self.default(keylist)
            return

        args = keylist[used:]

        if (best.flags == HAS_NO_ARG and args) or (best.flags == HAS_ARG and not args):
            if self.errortrap is not None:
                self.errortrap(keylist)

            return

        if best.flags == HAS_NO_ARG:
            best.function()
        else:
            best.function(args)

