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

def energy(s):
    # Drone sehat, laju awal 9 m/s, percepatan konstan nonnegatif, peti 0.8 kg.
    from .delivery import power
    v,a,n=9-s.wind,s.acceleration,s.panels
    dt=3/n
    pts=[(i*dt,power(9+a*i*dt,.8,s.wind)) for i in range(n+1)]
    def integral(p):
        return ((v+3*a)**(p+1)-v**(p+1))/(a*(p+1)) if a else 3*v**p
    exact=3*1.88+.01*integral(2)+.00032*integral(3)
    y=[val for _,val in pts]
    values=[dt*sum(y[:-1]),dt*(sum(y)-(y[0]+y[-1])/2),
            dt/3*(y[0]+y[-1]+4*sum(y[1:-1:2])+2*sum(y[2:-1:2]))]
    return pts,exact,[(name,x,abs(x-exact)) for name,x in zip(("Kiri","Trapesium","Simpson"),values)]
