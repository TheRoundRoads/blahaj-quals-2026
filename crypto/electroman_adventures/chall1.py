from Crypto.Util.number import getStrongPrime, getRandomInteger, bytes_to_long, long_to_bytes
from random import choice

class EL:
    def __init__(self):
        self.a = 123456789
        self.b = getRandomInteger(512)
        self.b = 1238435821
        self.g, self.q = 2, getStrongPrime(512)
        self.x, self.y = getRandomInteger(512), getRandomInteger(512)
        self.h = pow(self.g, self.x, self.q)
        self.dict = {}
    
    def _next(self):
        self.y = (self.a * self.y + self.b) % (self.q-1)

    def pub(self):
        return (self.q, self.g, self.h)
    
    def encrypt(self, m):
        self._next()
        q, g, h = self.pub()
        c1 = pow(g, self.y, q)
        c2 = m * pow(h, self.y, q) % q
        self.dict[c2] = m
        return (c1, c2)
    
    def decrypt(self, ct):
        c1, c2 = ct
        if c2 in self.dict:
            return self.dict[c2]
        q, g, _ = self.pub()
        self._next()
        if pow(g, self.y, q) != c1:
            return 297733869394
        s = pow(c1, self.x, q)
        m = c2 * pow(s, -1, q) % q
        return m
    
    def get_ephemeral_key(self):
        q, g, h = self.pub()
        self.y = getRandomInteger(10)
        y1 = pow(g, self.y, q)
        y2 = pow(h, self.y, q)
        return (self.y, y1, y2)

MESSAGES = (
    b"The song Electroman Adventures was created by Waterflame",
    b"Did you know this level is the only one to have its difficulty raised? It used to be Harder, then it became an Insane!",
    b"This might be a hot take but Electroman Adventures 2 is a cooler song",
    b"icantbelievewarriwroteanXXXXXXXchallandnameditelectromanadventuresjustbecausetheysharedthesamefirsttwoletters",
    b"oh hey! This uses a dictionary. Like Clubstep! You should try it out :]"
)
MENU = "===================\n1: Encrypt message\n2: Decrypt message\n3: Get Ephemeral Key\n===================\n>> "
def main():
    AdventureCryptosystem = EL()
    while True:
        c = int(input(MENU))
        if c == 1:
            m = bytes_to_long(choice(MESSAGES))
            c1, c2 = AdventureCryptosystem.encrypt(m)
            print(f"{c1 = }")
            print(f"{c2 = }")
        elif c == 2:
            c1 = int(input("c1: "))
            c2 = int(input("c2: "))
            m = long_to_bytes(AdventureCryptosystem.decrypt((c1, c2)))
            print("Message:", m.decode())
            if m == b"Hi can I has flag":
                print("Of course! Here's the flag:", open('flag.txt', 'r').read())
        elif c == 3:
            keys = AdventureCryptosystem.get_ephemeral_key()
            print("Ephemeral key =", keys)
            for _ in range(100000):
                AdventureCryptosystem._next()
        else:
            break

if __name__ == "__main__":
    main()