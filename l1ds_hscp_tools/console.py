
import rich

def out(s):
    rich.print(s)

def error(s):
    raise Exception(f"\n{s}")

