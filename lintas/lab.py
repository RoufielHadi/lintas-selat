"""Laboratorium Teluk Pagi. Grafik memakai satuan SI dan koordinat 640 x 360."""
from dataclasses import replace
from math import log10

import pygame as pg

from . import model as m
from .art import GOLD, MINT, RED, WHITE, box, line, panel, txt
from .experiment import Experiment, Settings

BG="#081d2c"
CARD="#103246"
GRID="#265267"
DIM="#accbd2"
BLUE="#82c5ff"
TABS=("Lintasan","Biseksi","Galat","Adaptif","Risiko")
NEWTON=pg.Rect(13,233,157,28)
FIELDS={
"samples":("Jumlah sampel",(32,64,128,256,512,1024,2048,4096)),
"seed":("Benih",(42,73,101,150,321)),
"drag":("Redaman k (1/s)",(.2,1.,2.,4.,5.,6.,8.)),
"adaptive_tol":("Toleransi RK45",(1e-2,1e-3,1e-4,1e-5,1e-6,1e-7,1e-8)),
"h":("Langkah h (s)",(.5,.25,.125,.0625,.03125,.015625)),
"tol":("Toleransi (s)",(.25,.1,.01,.001,.0001,.00001)),
"altitude":("Tinggi (m)",(10,12,14,16,18,20,22,24)),
"wind":("Angin (m/s)",(-6,-4,-2,0,2,4,6)),
"release":("Lepas (s)",tuple(i/8 for i in range(8,41))),
}
ROWS=(("h","tol","altitude","wind","release"),("tol","altitude"),("h","wind"),("h","drag","adaptive_tol","wind"),("release","wind","samples","seed"))
BACK=pg.Rect(554,6,74,24)
RESET=pg.Rect(13,267,157,27)
PLAY=pg.Rect(445,6,101,24)

def button(c,r,name,active=False):
    panel(c,*r,MINT if active else CARD,MINT if active else GRID)
    txt(c,name,r.centerx,r.centery-7,12,BG if active else WHITE,True)

def tab_rect(i):
    return pg.Rect(12+124*i,37,120,28)

def grid(c):
    for i in range(5):
        line(c,GRID,218,100+24*i,610,100+24*i)
    for i in range(9):
        line(c,GRID,218+49*i,100,218+49*i,196)

def dot(c,x,y,color,r=3):
    pg.draw.circle(c,color,(round(x),round(y)),r)

class Lab:
    def __init__(self):
        self.page=0
        self.row=0
        self.rebuild(Settings())

    def rebuild(self,settings):
        self.e=Experiment(settings)
        self.elapsed=0
        self.playing=True
        self.message=""

    def update(self,dt):
        if self.playing:
            self.elapsed+=dt

    def change(self,direction):
        key=ROWS[self.page][self.row]
        options=FIELDS[key][1]
        s=self.e.settings
        options=sorted(set(options)|{getattr(s,key)}) if key=="release" else options
        index=options.index(getattr(s,key))
        self.rebuild(replace(s,**{key:options[(index+direction)%len(options)]}))

    def select(self,i):
        self.page=i%len(TABS)
        self.row=0
        self.elapsed=0
        self.message=""
        self.playing=True

    def key(self,k):
        if k==pg.K_TAB:
            self.select(self.page+1)
        elif pg.K_1<=k<pg.K_1+len(TABS):
            self.select(k-pg.K_1)
        elif k in (pg.K_UP,pg.K_DOWN):
            self.row=(self.row+(1 if k==pg.K_DOWN else -1))%len(ROWS[self.page])
        elif k in (pg.K_LEFT,pg.K_RIGHT):
            self.change(1 if k==pg.K_RIGHT else -1)
        elif k==pg.K_n and self.page==4:
            self.rebuild(replace(self.e.settings,release=self.e.optimum))
        elif k==pg.K_r:
            self.rebuild(Settings())
        elif k==pg.K_SPACE:
            self.playing=not self.playing
        elif self.page==1 and k in (pg.K_COMMA,pg.K_PERIOD):
            self.playing=False
            self.elapsed=.5*max(0,min(len(self.e.history)-1,self.iteration+(1 if k==pg.K_PERIOD else -1)))

    def click(self,x,y):
        for i in range(len(TABS)):
            if tab_rect(i).collidepoint(x,y):
                return self.select(i)
        for i in range(len(ROWS[self.page])):
            if pg.Rect(13,74+38*i,157,36).collidepoint(x,y):
                self.row=i
                if x<49 or x>135:
                    self.change(1 if x>135 else -1)
                return
        if self.page==4 and NEWTON.collidepoint(x,y):
            self.key(pg.K_n)
        if RESET.collidepoint(x,y):
            self.key(pg.K_r)
        if PLAY.collidepoint(x,y):
            self.key(pg.K_SPACE)

    @property
    def iteration(self):
        return min(int(self.elapsed*2),len(self.e.history)-1)

    def draw(self,c):
        c.fill(BG)
        txt(c,"LAB NUMERIK",14,9,16,MINT)
        txt(c,"/  Teluk Pagi",144,11,12,DIM)
        button(c,BACK,"Esc Pulang")
        button(c,PLAY,"Jeda" if self.playing else "Lanjut")
        for i,name in enumerate(TABS):
            button(c,tab_rect(i),f"{i+1}  {name}",i==self.page)
        for i,key in enumerate(ROWS[self.page]):
            y=74+38*i
            active=i==self.row
            panel(c,13,y,157,36,CARD,MINT if active else GRID)
            name=FIELDS[key][0]
            txt(c,name,91,y+2,11,DIM,True)
            txt(c,f"{getattr(self.e.settings,key):g}",91,y+15,15,WHITE,True)
            for x,label in ((30,"<"),(153,">")):
                txt(c,label,x,y+9,15,MINT if active else DIM,True)
        button(c,RESET,"R   Atur ulang")
        panel(c,180,74,448,220,CARD,GRID)
        hint=(self.trajectory,self.bisection,self.errors,self.adaptive,self.risk)[self.page](c)
        txt(c,self.message or hint,14,303,12,GOLD)
        box(c,GRID,0,326,640,1)
        txt(c,"Tab  Halaman    ↑↓  Pilih    ←→  Ubah    Spasi  Jeda",14,335,12,DIM)

    def trajectory(self,c):
        e=self.e
        s=e.settings
        txt(c,"Tinggi (m)",191,80,11,DIM)
        txt(c,"Euler",320,80,12,GOLD)
        txt(c,"RK4",383,80,12,MINT)
        txt(c,"Jarak (m)",545,80,11,DIM)
        grid(c)
        target=e.route.ship(s.release+e.time)-s.release*e.cfg.speed
        left=min(0,target-m.RADIUS)
        right=max(target+m.RADIUS,*(f.distance for f in e.paths))
        def px(x):
            return round(218+392*(x-left)/(right-left))
        def pos(x,y):
            return px(x),round(196-96*max(0,y)/s.altitude)
        box(c,BLUE,px(target-m.RADIUS),195,px(target+m.RADIUS)-px(target-m.RADIUS),5)
        for x in (left,right):
            txt(c,f"{x:.1f}",px(x),201,10,DIM,True)
        txt(c,s.altitude,191,95,11,DIM)
        txt(c,"0",199,188,11,DIM)
        t=min(e.time,self.elapsed%(e.time+1))
        for path,color in zip(e.paths,(GOLD,MINT)):
            points=[pos(*path.point(e.time*i/96)) for i in range(97)]
            pg.draw.aalines(c,color,False,points)
            dot(c,*pos(*path.point(t)),color,4 if color==GOLD else 3)
        txt(c,"Metode    x (m)    |galat| m     Relatif   Eval   Bidik",191,218,12,DIM)
        for i,(name,x,err,pct,cost,dx) in enumerate(e.metrics):
            txt(c,f"{name:5}  {x:8.4f}   {err:10.3e}   {pct:8.2g}%   {cost:3}   {'Masuk' if abs(dx)<=m.RADIUS else 'Luar'}",191,239+22*i,12,(GOLD,MINT)[i])
        return f"T = {e.time:.6f} s   •   Garis biru = dek ±1,5 m. Coba perkecil h."

    def bisection(self,c):
        e=self.e
        j=self.iteration
        a,b,mid,f=e.history[j]
        txt(c,f"Pembelahan {j+1}/{len(e.history)}   •   sumbu waktu diperbesar tiap langkah",193,83,12,MINT)
        line(c,DIM,218,145,590,145,2)
        line(c,MINT,218 if f>0 else 404,145,404 if f>0 else 590,145,2)
        line(c,GOLD,404 if f>0 else 218,145,590 if f>0 else 404,145,5)
        for i,v in enumerate((a,mid,b)):
            x=218+186*i
            line(c,WHITE,x,137,x,154)
            txt(c,("a","tengah","b")[i],x,114,12,DIM,True)
            txt(c,f"{v:.6f}",x,161,11,WHITE,True)
        dot(c,218+372*(e.reference-a)/(b-a),145,MINT,5)
        txt(c,f"f(tengah) = {f:+.6f} m    Emas = selang berikutnya",193,189,12,GOLD)
        txt(c,f"Hasil akhir   T = {e.time:.8f} s    n = {len(e.history)}",193,219,13,WHITE)
        txt(c,f"|ΔT| = {abs(e.time-e.reference):.3e} s   ≤   {3/2**len(e.history):.3e} s",193,242,12,MINT)
        txt(c,f"Residu tinggi = {e.residual:+.6f} m",193,266,12,WHITE)
        return "Koma / titik  Mundur / maju satu iterasi. Titik hijau = akar acuan."

    def errors(self,c):
        e=self.e
        txt(c,"log10 galat x (m)     T tetap 2 s        h dibagi dua →",190,80,12,DIM)
        grid(c)
        for i,v in enumerate((1,-2,-5,-8,-11)):
            txt(c,v,191,94+24*i,11,DIM)
        for i,color in enumerate((GOLD,MINT)):
            rows=e.series[i*6:i*6+6]
            pts=[]
            for j,(name,h,err,p,cost) in enumerate(rows):
                x=218+76*j
                y=100+8*(1-log10(max(err,1e-14)))
                pts.append((x,y))
                dot(c,x,y,color,5 if h==e.settings.h else 2)
                if not i:
                    txt(c,f"{h:g}",x,205,10,DIM,True)
                if h==e.settings.h:
                    order=f"{p:.3f}" if p is not None else "  -  "
                    txt(c,f"{name:5}  E={err:.2e} m   p={order}   {cost:3} evaluasi",192,229+25*i,12,color)
            pg.draw.aalines(c,color,False,pts)
        return "p = log2(E(h) / E(h/2)). Target orde Euler 1 dan RK4 4."

    def adaptive(self,c):
        e=self.e
        txt(c,"RK45   h (s) per percobaan",192,81,12,WHITE)
        txt(c,"Diterima",445,81,12,MINT)
        txt(c,"Ditolak",537,81,12,RED)
        grid(c)
        scale=max(a[1] for a in e.attempts)
        txt(c,f"{scale:.2g}",185,95,11,DIM)
        txt(c,"0",196,189,11,DIM)
        w=390/len(e.attempts)
        for i,(_,h,_,ok) in enumerate(e.attempts):
            size=max(2,95*h/scale)
            box(c,MINT if ok else RED,219+i*w,196-size,max(1,w-1),size)
        accepted=sum(a[-1] for a in e.attempts)
        _,err,n=e.adaptive
        txt(c,f"RK45   {accepted} lolos / {len(e.attempts)-accepted} ditolak   E={err:.1e} m   {n} eval",190,207,12,MINT)
        for i,(name,gain,error,cost) in enumerate(e.stability):
            state="Stabil" if gain<1 else ("Batas" if gain==1 else "Tak stabil")
            txt(c,f"{name:5} |R|={gain:.3f}  {state:10} E={error:.1e} m   {cost} eval",190,235+i*23,12,GOLD if gain<1 else RED)
        return "Uji 2 s: v' = k(w-v). Kecilkan h sampai |R| < 1 untuk kedua metode."

    def risk(self,c):
        button(c,NEWTON,"N   Pakai Newton")
        e=self.e
        n,p,lo,hi=e.risk[-1]
        txt(c,"Peluang masuk  •  RK4  •  Interval Wilson 95%",192,80,12,WHITE)
        grid(c)
        for i,text in enumerate(("100%","50%","0%")):
            txt(c,text,188,94+i*48,11,DIM)
        for i,(count,val,lower,upper) in enumerate(e.risk):
            x=242+48*i
            line(c,BLUE,x,196-upper*96,x,196-lower*96,3)
            dot(c,x,196-val*96,MINT,4)
            txt(c,count,x,199,10,DIM,True)
        txt(c,f"N={n}   p={p:.2%}   IK 95% [{lo:.2%}, {hi:.2%}]",192,218,12,MINT)
        txt(c,f"Saat ini   d={e.offset:+.3f} m    J=d²={e.offset**2:.4f} m²",192,241,12,WHITE)
        txt(c,f"Newton  r={e.optimum:.5f} s    d={e.best_offset:+.3f} m    p={e.best_probability:.1%}",192,265,12,GOLD)
        return "Gangguan seragam ±2 m/s. N meminimalkan d² pada angin nominal."
