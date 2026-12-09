class Shima:
    def __init__(self, vasi, ypsos):
        self.vasi = vasi
        self.ypsos = ypsos
    def yp_emvadon(self):
        emv=self.vasi*self.ypsos
        print("Το εμβαδόν είναι: ", emv)
class Tetragono(Shima):
    pass
class Orthogonio(Shima):
    pass
class Trigono(Shima):
    def yp_emvadon(self):
        emv=(self.vasi*self.ypsos)/2
        print("Το εμβαδόν είναι: ", emv)
tet_1 = Tetragono(4,4)
tet_2 = Tetragono(3,3)
orthogonio_1 = Orthogonio(3,7)
orthogonio_2 = Orthogonio(2,4) #<--
trigono_1 = Trigono(1,20)
trigono_2 = Trigono(5,5) #<--

print("Η βάση ισούται με: ", tet_1.vasi)
print("Το ύψος ισούται με: ", tet_1.ypsos)
tet_1.yp_emvadon()

print("Η βάση ισούται με: ",tet_2.vasi)
print("Το ύψος ισούται με: ",tet_2.ypsos)
tet_2.yp_emvadon()

print("Η βάση ισούται με: ", orthogonio_1.vasi)
print("Το ύψος ισούται με: ", orthogonio_1.ypsos)
orthogonio_1.yp_emvadon()

print("Η βάση ισούται με: ", orthogonio_2.vasi)  #<---
print("Το ύψος ισούται με: ", orthogonio_2.ypsos)  #<--
orthogonio_2.yp_emvadon()  #<---

print("Η βάση ισούται με: ", trigono_1.vasi)
print("Το ύψος ισούται με: ", trigono_1.ypsos)
trigono_1.yp_emvadon()

print("Η βάση ισούται με: ", trigono_2.vasi)  #<--
print("Το ύψος ισούται με: ", trigono_2.ypsos)  #<--
trigono_2.yp_emvadon()  #<--