class sxima:
    def __init__(self,basi,ypsos):
        self.basi=basi
        self.ypsos=ypsos
    def yp_embadon(self):
        print ("Το εμβαδόν του σχήματος είναι: ",self.basi * self.ypsos)
class tetragono(sxima):
    pass
t1=tetragono(5,5)
t2=tetragono(8,8)
class orthogonio(sxima):
    pass
o1=orthogonio(7,3)
o2=orthogonio(10,2)
class trigono(sxima):
    pass
tr1=trigono(1,3)
tr2=trigono(5,8) 
t1.yp_embadon()
t2.yp_embadon()
o1.yp_embadon()
o2.yp_embadon()
tr1.yp_embadon()
tr2.yp_embadon()  