import toml

class TomlFileReading:
    def read_file(self,path_file):
        value_file = None
        with open(path_file,"r") as f:
           value_file = toml.load(path_file)
        return value_file