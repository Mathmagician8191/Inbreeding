import json
from time import perf_counter
from shared_data import MALE, FEMALE, GENDERS, family, data

relationship_cache = {}

def get_relationship(person_a, person_b):
  if person_a == person_b:
    return 1 + individuals[person_a]["inbreeding"]
  pair = tuple(sorted((person_a, person_b)))
  return relationship_cache[pair]

def store_relationship(person_a, person_b, relationship):
  pair = tuple(sorted((person_a, person_b)))
  assert pair not in relationship_cache, pair
  relationship_cache[pair] = relationship

start = perf_counter()

people = {}

redundant = {}

individuals = {}

for i, person in enumerate(data):
  name = person["name"]
  assert name not in people, f"Duplicate name {name}"
  gender = person["gender"]
  if gender not in GENDERS:
    print(f"Invalid gender {gender} for {name}")
  mother_index = None
  father_index = None
  father_name = None
  mother_name = None
  inbreeding = 0
  if "father" in person or "mother" in person:
    if "father" in person:
      father_name = person["father"]
      if father_name in redundant:
        redundant[father_name] += 1
      if father_name in people:
        father = people[father_name]
        father_index = father["index"]
        if father["gender"] != MALE:
          print(f"Invalid father gender {father["gender"]} for {father_name}")
      else: 
        print(f"Invalid father {father_name}")
    if "mother" in person:
      mother_name = person["mother"]
      if mother_name in redundant:
        redundant[mother_name] += 1
      if mother_name in people:
        mother = people[mother_name]
        mother_index = mother["index"]
        if mother["gender"] != FEMALE:
          print(f"Invalid mother gender {mother["gender"]} for {mother_name}")
      else:
        print(f"Invalid mother {mother_name}")
    redundant[name] = 1
  else:
    redundant[name] = 0
  for individual in individuals:
    relationship = 0
    if father_index:
      relationship += get_relationship(father_index, individual) / 2
    if mother_index:
      relationship += get_relationship(mother_index, individual) / 2
    store_relationship(i + 1, individual, relationship)
  if father_index and mother_index:
    inbreeding = get_relationship(father_index, mother_index) / 2
    if inbreeding > 0:
      del redundant[name]
  else: inbreeding = 0
  person = {
    "gender" : gender,
    "index" : i + 1,
  }
  people[name] = person
  individual = {
    "name" : name,
    "gender" : gender,
    "father" : father_index,
    "mother" : mother_index,
    "inbreeding" : inbreeding,
  }
  individuals[i + 1] = individual

print(f"{perf_counter() - start:.2f}s")

redundant = [name for name, count in redundant.items() if count <= 1]
if len(redundant) > 0:
  print("Redundant: " + "; ".join(redundant))

# sort the dictionary
inbred = sorted(individuals.items(), key=lambda i: i[1]["inbreeding"], reverse=True)
individuals = dict(inbred)

with open(f"{family}.json", "w") as file:
  json.dump(individuals, file, indent=2)
