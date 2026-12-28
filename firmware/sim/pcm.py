# Peak-current-mode model of the 96 V stage with the chosen UCC28950 network.
# Assumed: ideal op amp clamped 0.25-4.25 V, 0.85 V ramp offset, 100 ns CS delay, Lmag 240 uH,
# Lr 1.5 uH duty loss, C 1340 uF with 5 mohm ESR, sync rectifiers on above 10 A else diodes.
# Not modelled: burst mode, ringing, noise, saturation, temperature, soft start.
Lo,Co,ESR,Lm,Lr=3.3e-6,1340e-6,0.005,240e-6,1.5e-6
Rcs,me=13.0,0.040e6
R3,R4,R5,C1,C2,V1=2370.0,11000.0,13300.0,1.0e-9,33e-9,2.5
T,dt=5e-6,50e-9

def run(vin,lo,hi,c=Co,esr=ESR):
    vo=vc=14.0; il=lo; vfb=v2=0.0; comp=1.5; t=0.0; i=lo
    vmin,vmax,pk=99,0,0
    N=int(T/dt)
    for k in range(1600):                       # 8 ms of half cycles
        t0=k*T; on=True; td=None
        start=2*Lr*(il/4)/(vin*T)*T             # duty lost while primary current reverses
        for n in range(N):
            tt=n*dt; i=hi if 2e-3<t0<5e-3 else lo
            if on and tt>start:
                im=vin*(tt-start)/Lm
                cs=(il/4+im)/100*Rcs + me*tt
                if td is None and (cs>=min(2.0,comp-0.85) or tt>0.95*T): td=tt+100e-9
                if td is not None and tt>=td: on=False
            vf=0.03 if il>10 else 0.9
            vsw=(vin/4 if on and tt>start else 0)-vf
            il+=(vsw-vo-il*0.004)/Lo*dt
            if il<0 and il+0>-1e9 and vf>0.5: il=0.0
            vc+=(il-i)/c*dt; vo=vc+esr*(il-i)
            iin=(vo-V1)/R4-V1/R3
            v1d=(iin-(vfb-v2)/R5)/C1; v2d=(vfb-v2)/R5/C2
            vfb+=v1d*dt; v2+=v2d*dt
            comp=V1-vfb
            if comp>4.25: comp=4.25; vfb=V1-comp
            if comp<0.25: comp=0.25; vfb=V1-comp
            if t0>1.5e-3: vmin=min(vmin,vo); vmax=max(vmax,vo); pk=max(pk,il/4)
    return vmin,vmax,pk,vo

if __name__=="__main__":
    for vin in (82,96,110):
        for lo,hi in ((1,8),(1,30),(2,36)):
            a,b,p,end=run(vin,lo,hi)
            print(f"{vin:3d} V  {lo}->{hi:2d}->{lo} A instant: min {a:.2f}  max {b:.2f}  end {end:.2f}")
    a,b,_,end=run(96,2,36,900e-6,0.008); print(f"worn capacitors (900 uF, 8 mohm), 2->36: min {a:.2f} max {b:.2f}")
