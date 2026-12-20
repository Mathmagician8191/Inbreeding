import pyjson5
from sys import argv

MALE = "M"
FEMALE = "F"
GENDERS = [MALE, FEMALE]

family = argv[1] if len(argv) > 1 else input("Family: ")

with open(f"{family}.json5") as file:
  data = pyjson5.load(file)
