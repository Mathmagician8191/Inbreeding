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
  while len(paths) > 0:
    for path in paths:
      *path, ancestor = path
      if ancestor not in tiers: tiers[ancestor] = []
      path_set = set(path)
      assert len(path) == len(path_set)
      tiers[ancestor].append(path_set)
    new_paths = []
    for path in paths:
      target = path[-1]
      data = individuals[target]
      father = data["father"]
      mother = data["mother"]
      if father:
        new_paths.append(path + (father,))
      if mother:
        new_paths.append(path + (mother,))
    paths = new_paths
  ancestor_cache[person] = tiers
  return tiers

def suffix(number: int) -> str:
  if number//10 == 1:
    return "th"
  digit = number % 10
  if digit == 1:
    return "st"
  elif digit == 2:
    return "nd"
  elif digit == 3:
    return "rd"
  else: return "th"

counts_dict = {
  0.5: "half ",
  1: "",
  2: "double ",
  3: "triple ",
  4: "quadruple ",
}

def counts(number: int) -> str:
  if number in counts_dict:
    return counts_dict[number]
  else:
    if int(number) == number:
      number = int(number)
    return f"{number}x "

quantity_dict = {
  1: "once",
  2: "twice",
  3: "thrice",
}

def quantity(number: int) -> str:
  if number in quantity_dict:
    return quantity_dict[number]
  else:
    return f"{number}x"

def relationship(father_path_len: int, mother_path_len: int):
  match father_path_len, mother_path_len:
    case 0, 0:
      return "self"
    case 0, mother:
      if mother == 1:
        return "father/daughter"
      else:
        greats = "great-" * (mother - 2)
        return f"{greats}grandfather/{greats}granddaughter"
    case father, 0:
      if father == 1:
        return "mother/son"
      else:
        greats = "great-" * (fdther - 2)
        return f"{greats}grandmother/{greats}grandson"
    case 1, 1:
      return "sibling"
    case 1, mother:
      if mother == 2:
        return "uncle/niece"
    case father, 1:
      if father == 2:
        return "aunt/nephew"
    case _:
      degree = min(father_path_len, mother_path_len) - 1
      end = suffix(degree)
      removal = abs(father_path_len - mother_path_len)
      if removal == 0:
        return f"{degree}{end} cousins"
      else:
        return f"{degree}{end} cousins {quantity(removal)} removed"

def inbreeding_coefficient(father, mother):
  parents = (father, mother)
  if parents in inbreeding_cache:
    return inbreeding_cache[parents]
  father_tiers = track_ancestors(father)
  mother_tiers = track_ancestors(mother)
  inbreeding = 0
  relations = {}
  for ancestor, father_paths in father_tiers.items():
    # for the path to be disjoint, it must pass through 2 of the ancestor's children
    if individuals[ancestor]["children"] < 2:
      continue
    for ancestor2, mother_paths in mother_tiers.items():
      if ancestor == ancestor2:
        for father_path in father_paths:
          for mother_path in mother_paths:
            valid = father_path.isdisjoint(mother_path)
            if valid:
              father_path_len = len(father_path)
              mother_path_len = len(mother_path)
              relation_weight = 1 if father_path_len == 0 or mother_path_len == 0 else 0.5
              relation_name = (father_path_len, mother_path_len)
              if relation_name not in relations:
                relations[relation_name] = 0
              relations[relation_name] += relation_weight
              unique_people = father_path_len + mother_path_len + 1
              ancestor_inbreeding = individuals[ancestor]["inbreeding"]
              inbreeding += 0.5 ** unique_people * (1 + ancestor_inbreeding)
  relations = [f"{counts(count)}{relationship(*relation)}" for relation, count in relations.items()]
  inbreeding_cache[parents] = inbreeding, relations
  return inbreeding, relations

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
        individuals[father_index]["children"] += 1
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
        individuals[mother_index]["children"] += 1
        if mother["gender"] != FEMALE:
          print(f"Invalid mother gender {mother["gender"]} for {mother_name}")
      else:
        print(f"Invalid mother {mother_name}")
    redundant[name] = 1
  else:
    redundant[name] = 0
  if father_index and mother_index:
    inbreeding, relations = inbreeding_coefficient(father_index, mother_index)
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
    "children" : 0,
  }
  if inbreeding > 0:
    individual["relations"] = relations
  individuals[i + 1] = individual

print(f"{perf_counter() - start:.2f}s")

redundant = [name for name, count in redundant.items() if count <= 1]
if len(redundant) > 0:
  print("Redundant: " + "; ".join(redundant))

for individual in individuals.values():
  del individual["children"]

# sort the dictionary
inbred = sorted(individuals.items(), key=lambda i: i[1]["inbreeding"], reverse=True)
individuals = dict(inbred)

with open(f"{family}.json", "w") as file:
  json.dump(individuals, file, indent=2)
