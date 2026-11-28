def test(max: int):
    for x in range(max):
        yield x

g = test(10)

print(type(g))


for x in g:
    print(x)