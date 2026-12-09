import random

p = 2742667185589301331244683871536024854642012681552310934493888300192000138919535605569698769309689422134512227324606178905935588879414851553575250986064247976567130591774823088343815953382254815147160965490948808212873380564043119792243772436063699003481622942522601660986390173048280705009112264726426804738019
q = 37869814756562817071457257441563321931819
g = 2600292272307704865944464604866798665348070481635598329629135938952977729871347761312620014278349676487534739290631901005802565452801755782289280628880644633233037338745771052185369158810268394298121843395838236857659601151230788842543382908509077269222595211035010769459115064626756334132002677524221262606395

assert pow(g,q,p)==1

x = random.randint(1, q-1) 
h = pow(g, x, p) 

db = {h:x, g:1, 1:0}

def Club(gx, gy):
    gxy = -1
    if gx in db and gy in db:
        gxy = pow(gx, db[gy], p)
        db[gxy] = (db[gx] * db[gy]) % (p-1)  # take mod (p-1) because of fermat's little theorem
    if gx in db:
        gxy = pow(gy, db[gx], p)
    if gy in db:
        gxy = pow(gx, db[gy], p)
    return gxy

def Step(gx):
    if gx in db:
        val = pow(db[gx], -1, q)
        res = pow(g, val, p)
        db[res] = val
        return res
    return -1

def Clubstep(z, x, y):
    if x in db and y in db and z == x * y % p: 
        db[z] = (db[x] + db[y]) % (p-1)
        return 1
    return -1

def Flag(x):
    if pow(g, x, p) == h:
        return open('flag.txt', 'r').read()
    return -1

def PRESS_START():
    print(f'{g = }\n{q = }\n{h = }\n')
    while True:    
        for k, v in db.items():
            print(f"{k}: {v}")
        choice = int(input("------------\n1.Club\n2.Step\n3.Clubstep\n4.Flag\n------------\n>> ")) % 4
        inputs = [int(i) for i in str(input("Enter Inputs\n>> ")).split(',')]
        response = [Flag, Club, Step, Clubstep][choice](*inputs)
        if response == -1:
            print("ERROR. CLUBSTEPPING OUTTA HEREE")
            exit()
        else:
            print("Response:", response)

if __name__ == '__main__':
    PRESS_START()