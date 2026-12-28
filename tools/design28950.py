# UCC28950 component values for the 96 V board, using SLUSDB2B equations.
from math import pi
a1,CT,Lo,Co,ESR,Fsw=4,100,3.3e-6,400e-6,0.008,100e3
Lmag=240e-6   # ASSUMED (8 turns on ungapped ETD49): measure the wound T1
ip=(36+10.4/2)/a1 + 82*0.76/(Lmag*2*Fsw)
rcs=(2-0.3)/(ip/CT*1.1); print("Ip %.1f A  Rcs %.1f ohm (use 13)"%(ip,rcs))
Rcs,R4,fpp=13,11e3,Fsw/2; fc=fpp/10; Rl=14**2/50
s=2j*pi*fc
G=a1*CT*Rl/Rcs*(1+s*ESR*Co)/(1+s*Rl*Co)/(1+s/(2*pi*fpp)+(s/(2*pi*fpp))**2)
R5=R4/abs(G); print("R5 %.0f  C2 %.2g  C1 %.2g"%(R5,1/(2*pi*R5*fc/5),1/(2*pi*R5*fc*2)))
md=14/Lo*Rcs/(a1*CT); print("inductor downslope %.3f V/us; half = %.3f"%(md/1e6,md/2e6))
print("Fsw %.1f kHz (RT 60.4k); Tab %.0f ns (13k); Taf %.0f ns (20k); Tmin %.0f ns (24.9k); Tss %.0f ms (150nF)"%(
 2500/(60.4/2.5+1), 13e3*5/.22*1e-3-12.6, 20e3*5/2.063*1e-3-1.3, 5.92*24.9, 150e-9*3.05/25e-6*1e3))
