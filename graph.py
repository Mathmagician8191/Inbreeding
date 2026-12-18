import json
from sys import argv

def to_rgb(number):
  if number == 0:
    return 0, 255, 0
  r = 255
  if number > 0.5:
    g = 0
    b = int((number - 0.5) * 510)
  elif number > 0.125:
    g = int((0.5 - number) * 680)
    b = 0
  else:
    g = 255
    b = int((0.125 - number) * 2040)
  return r, g, b

family = argv[1] if len(argv) > 1 else input("Family: ")

with open(f"{family}.json") as file:
  data = json.load(file)

people = []
relations = []

for index, item in data.items():
  r, g, b = to_rgb(item["inbreeding"])
  gender = "man" if item["gender"] == "M" else "woman"
  people.append(f'\n  I{index} [label="{item["name"]}", fontcolor="#{r:02x}{g:02x}{b:02x}", class="{gender}"]')
  father = item["father"]
  if father is not None:
    relations.append(f"\n  I{father} -> I{index}")
  mother = item["mother"]
  if mother is not None:
    relations.append(f"\n  I{mother} -> I{index}")

result = '''digraph {
  bgcolor="black"
  stylesheet="style.css"''' + "".join(people) + "".join(relations) + "\n}"

with open(f"{family}.dot", "w") as file:
  file.write(result)
