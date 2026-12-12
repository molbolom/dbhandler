

# datahandler.py

dbhandler library for utilizing and working with databases in the python language. 

The purpose of this is to train my mind into studying the syntax, libraries, and utilities for programming in python, as well as to have a basis for studying Data Analysis via my personal interests. 

This is a complete rewrite of my original dbhandler library, with faster routines and will utilize pandas for working with databases.

Road map:

* Extensible: One will be able to write their own python scripts that can be read via scripts to automate working with data.


## Scripting examples: 

ran via `dbhandler.py -s myscript`

```

# connect backend:data_name
# backend will be the data base that will be read from.
# data_name is a unique name that can be used for reading from.

connect csv:Test_Data_001 file = "test_data.csv";

#  read without any arguments will read all the data from the file.
#  read data_name will read from the unique data_name given during connect.

read Test_Data_001 

#  If you want bad records read, give a name to the data.

read Test_Data_001 errors to baddata

# load will load a python script that the user created for doing extra work
# with the data.

load myfuncs

help function # Print out help for the function.

help myfuncs.function # Print out help for a function the user wrote.

```

So far a lot of this hasn't been implemented yet as this is a work in progress.
