import json
from random import choice
from time import perf_counter
from shared_data import MALE, FEMALE, GENDERS, family, data

GENOME_SIZE = 500000

start = perf_counter()

def generate_genome(heterozygous=False):
  global genome_index
  if heterozygous:
    data = (genome_index, genome_index + 1)
    genome_index += 2
  else:
    data = (genome_index,)
    genome_index += 1
  return [data for x in range(GENOME_SIZE)]

def breed(father, mother):
  genome = []
  inbreeding = 0
  for i in range(GENOME_SIZE):
    father_gene = choice(father[i])
    mother_gene = choice(mother[i])
    if father_gene == mother_gene:
      inbreeding += 1
    genome.append((father_gene, mother_gene))
  return genome, inbreeding / GENOME_SIZE

people = {}

redundant = {}

individuals = {}

genome_index = 0

for i, person in enumerate(data):
  name = person["name"]
  assert name not in people, f"Duplicate name {name}"
  gender = person["gender"]
  if gender not in GENDERS:
    print(f"Invalid gender {gender} for {name}")
  mother_index = None
  father_index = None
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
        father_genome = father["genome"]
      else: 
        print(f"Invalid father {father_name}")
        father_genome = generate_genome()
    else: father_genome = generate_genome()
    if "mother" in person:
      mother_name = person["mother"]
      if mother_name in redundant:
        redundant[mother_name] += 1
      if mother_name in people:
        mother = people[mother_name]
        mother_index = mother["index"]
        if mother["gender"] != FEMALE:
          print(f"Invalid mother gender {mother["gender"]} for {mother_name}")
        mother_genome = mother["genome"]
      else:
        print(f"Invalid mother {mother_name}")
        mother_genome = generate_genome()
    else: mother_genome = generate_genome()
    genome, inbreeding = breed(father_genome, mother_genome)
    if inbreeding == 0:
      redundant[name] = 1
  else:
    redundant[name] = 0
    genome = generate_genome(True)
  person = {
    "gender" : gender,
    "genome" : genome,
    "index" : i,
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
