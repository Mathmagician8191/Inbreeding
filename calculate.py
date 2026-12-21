import json
from time import perf_counter
from shared_data import MALE, FEMALE, GENDERS, family, data

inbreeding_cache = {}
ancestor_cache = {}

def track_ancestors(person):
  if person in ancestor_cache:
    return ancestor_cache[person]
  paths = [(person,)]
  tiers = {}
  tier = 0
  while len(paths) > 0:
    tiers[tier] = paths
    tier += 1
    new_paths = []
    for path in paths:
      target = path[-1]
      data = people[target]
      father = data["father"]
      mother = data["mother"]
      if father:
        new_paths.append(path + (father,))
      if mother:
        new_paths.append(path + (mother,))
    paths = new_paths
  ancestor_cache[person] = tiers
  return tiers

def inbreeding_coefficient(father, mother):
  parents = (father, mother)
  if parents in inbreeding_cache:
    return inbreeding_cache[parents]
  father_tiers = track_ancestors(father)
  mother_tiers = track_ancestors(mother)
  inbreeding = 0
  for father_tier, father_paths in father_tiers.items():
    for mother_tier, mother_paths in mother_tiers.items():
      for father_path in father_paths:
        for mother_path in mother_paths:
          if father_path[-1] == mother_path[-1]:
            unique_people = len(set(father_path + mother_path))
            valid = unique_people == len(father_path) + len(mother_path) - 1
            if valid:
              ancestor_inbreeding = people[father_path[-1]]["inbreeding"]
              inbreeding += 0.5 ** unique_people * (1 + ancestor_inbreeding)
  inbreeding_cache[parents] = inbreeding
  return inbreeding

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
        father_name = None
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
        mother_name = None
    redundant[name] = 1
  else:
    redundant[name] = 0
  if father_index and mother_index:
    inbreeding = inbreeding_coefficient(father_name, mother_name)
    if inbreeding > 0:
      del redundant[name]
  else: inbreeding = 0
  person = {
    "gender" : gender,
    "father" : father_name,
    "mother" : mother_name,
    "index" : i,
    "inbreeding" : inbreeding,
  }
  people[name] = person
  individual = {
    "name" : name,
    "gender" : gender,
    "father" : father_index,
    "mother" : mother_index,
    "inbreeding" : inbreeding,
  }
  individuals[i] = individual

print(f"{perf_counter() - start:.2f}s")

redundant = [name for name, count in redundant.items() if count <= 1]
if len(redundant) > 0:
  print("Redundant: " + "; ".join(redundant))

# sort the dictionary
inbred = sorted(individuals.items(), key=lambda i: i[1]["inbreeding"], reverse=True)
individuals = dict(inbred)

with open(f"{family}.json", "w") as file:
  json.dump(individuals, file, indent=2)
