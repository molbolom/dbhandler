

class csv_dbhandler:

    @classmethod
    def load_file(connect = None, filename):
        try:
            connect["dataframe"] = pandas.read_csv(connect["source"])
            return(True)
        except:
            print(f"Error: Can not load file {connect['source']}.")
            return(False)
        

    @classmethod
    def init(self, argv, commands = None, connect = None):
        if commands == None:
            print("Can't initialize commands.")
            return(False)
        if connect == None:
            print("No connection to connect to.")
            return(False)

        if self.load_file(connect, argv[0]) == False:
            return(False)
