"""Percobaan pelengkap untuk laboratorium. Waktu dalam s, jarak dalam m."""
from math import exp
from . import model as m

ROOTS=("Biseksi","Newton","Secant","Regula Falsi")

def roots(s):
    def f(t):
        return m.height(t,s.altitude)
    for name in ROOTS:
        a,b=0.,6.
        if name=="Newton":
            b=2.
        rows=[]
        for _ in range(80):
            if name=="Biseksi":
                x=(a+b)/2
            elif name=="Newton":
                x=b-f(b)/(49.05*(exp(-.2*b)-1))
            else:
                x=b-f(b)*(b-a)/(f(b)-f(a))
            value=f(x)
            rows.append((a,b,x,value))
            # Satu kriteria untuk semua metode di halaman ini.
            if abs(value)<=s.root_tol:
                break
            if name in ("Newton","Secant"):
                a,b=b,x
            elif value>0:a=x
            else:b=x
        yield name,rows

def odes(s,stages):
    for method,cost in (("Euler",1),("Heun",2),("Midpoint",2),("RK4",4)):
        x,v=0.,10.
        rows=[(0.,x,v,0.,0)]
        for i in range(1,round(2/s.h)+1):
            x,v=m.step(x,v,s.wind,s.h,method,stages=stages)
            t=i*s.h
            rows.append((t,x,v,abs(x-m.exact_x(t,10,s.wind)),i*cost))
        yield method,rows,cost
