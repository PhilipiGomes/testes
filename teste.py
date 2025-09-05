orig_coords = [
    (74, 646), (74.5, 468.5), (119, 469), (433, 559),
    (373.5, 447.5), (544, 435), (412.5, 45.5),
    (242, 180), (580, 399), (96.75, 468.75)
]

# adiciona altura fixa = 100 na posição de índice 1
orig_coords = [(x, 100, y) for x, y in orig_coords]

print(orig_coords)
