class atomo:
    def __init__(self,onoma,eponymo,ilikia):
        self.onoma=onoma
        self.eponymo=eponymo
        self.ilikia=ilikia
    def emfanise(self):
        print("το όνομα μου είναι: "+self.onoma)
        print("το επίθετο μου είναι: "+self.eponymo)
        print("Η ηλικία μου είναι: ",self.ilikia)
class spoudastis(atomo):
    pass
s1=spoudastis("dimitris","mitsos",31)
s2=spoudastis("giannis","okkas",19)
s3=spoudastis("basilis","petros",23)
class ergazomenos(atomo):
    pass
e1=ergazomenos("maria","memitsa",43)
e2=ergazomenos("danai","giorgou",56)
e3=ergazomenos("anastasia","iosifidou",46)
s1.emfanise()
s2.emfanise()
s3.emfanise()
e1.emfanise()
e2.emfanise()
e3.emfanise()