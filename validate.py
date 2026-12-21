import json
from sys import argv

file1, file2 = argv[1:]

with open(file1) as file:
  data1 = json.load(file)

with open(file2) as file:
  data2 = json.load(file)

assert set(data1) == set(data2), "Trying to compare different family trees"

max_error = 0
max_error_person = None
total_error = 0
inbred = 0

for key, item1 in data1.items():
  item2 = data2[key]
  assert item1["name"] == item2["name"], "Name difference"
  assert item1["gender"] == item2["gender"], "Gender difference"
  assert item1["father"] == item2["father"], "Tree structure difference (father)"
  assert item1["mother"] == item2["mother"], "Tree structure difference (mother)"
  if item1["inbreeding"] == 0:
    assert item2["inbreeding"] == 0
  else:
    assert item2["inbreeding"] > 0
    error = abs(item1["inbreeding"] - item2["inbreeding"])
    total_error += error
    if error > max_error:
      max_error = error
      max_error_person = item1["name"]
    inbred += 1

print(f"Maximum error: {max_error} for {max_error_person}")
print(f"Average error: {total_error / inbred}")
print(f"{inbred} inbred individuals")
