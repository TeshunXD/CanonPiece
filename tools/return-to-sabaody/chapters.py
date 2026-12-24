import build_rs as B
C=[(517,4196,'Opening'),(517,520,'Two years later'),(517,9508,'Sabaody Archipelago'),(517,12482,'Soul King Brook'),(517,16500,'Sanji arrives'),(517,23118,'Usopp and Nami'),(517,30601,'The wrong Luffy'),(518,7600,'Leaving the Kuja ship'),(518,18995,'Robin is followed'),(518,19753,'Luffy’s Haki'),(518,28276,'Zoro’s boat'),(519,5392,'Robin and Franky'),(519,10134,'Farewell concert'),(519,23492,'Chopper finds the crew'),(519,32117,'Grove 46'),(520,15828,'The Navy on stage'),(520,20200,'Franky’s new body'),(520,30592,'Rayleigh’s news'),(521,6533,'Brook gets away'),(521,11019,'Fake Straw Hats surrounded'),(521,18398,'Pacifistas'),(521,23668,'The real Luffy'),(521,29255,'Zoro and Sanji'),(521,31425,'Goodbye, Rayleigh'),(522,14080,'Back on the Sunny'),(522,20199,'Hancock’s help'),(522,29701,'Set sail'),(522,33493,'To be continued')]
P=list(zip(B.SEGS,B.starts()));R=[]
for e,f,n in C:
    for s,p in P:
        if s[0]==e and s[1]<=f<s[2]: R.append((round((p+f-s[1])*1001/24000,3),n));break
    else: print('MISSING',e,f,n)
assert R==sorted(R); D=round(B.FR*1001/24000,3); print(D); print('['+', '.join(f"[{t:g}, '{n}']" for t,n in R)+']')
