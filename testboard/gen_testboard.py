#!/usr/bin/env python3
# UCC28950 controller test board (12-16 V only, no power stage).
#   python3 gen_testboard.py sch OUT      schematic (uses ../tools/gen_converter.py)
#   python3 gen_testboard.py pcb OUT      placement + Specctra DSN   (KiCad 7 python)
#   python3 gen_testboard.py finish OUT   import routes, pour, DRC, gerbers
import sys, os, re, json
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(HERE,"../tools"))
import gen_converter as gc, fplib
NAME="UCC28950_testboard"

def hdr(n,names=None):
    pins=[(str(i+1),str(i+1)) for i in range(n)]
    return (pins,[],3*gc.G,f"Pin header 1x{n}","J")
for n in (2,3,6,8): gc.SYMS[f"HDR{n}"]=hdr(n)
gc.SYMS["POT"]=([("CCW","1"),("CW","3")],[("W","2")],3*gc.G,"Trimmer 10k (Bourns 3296W)","RV")

def smd(name,pads,w,h): return dict(name=name,pads=pads,crt=(-w/2,-h/2,w/2,h/2),smd=True)
def tht(name,pts,d,drill,w,h):
    return dict(name=name,pads=[(str(i+1),x,y,d,d,"circle",drill) for i,(x,y) in enumerate(pts)],crt=(-w/2,-h/2,w/2,h/2),smd=False)
R0805=smd("R0805",[("1",-0.95,0,1.0,1.3,"roundrect",None),("2",0.95,0,1.0,1.3,"roundrect",None)],3.4,1.9)
def header(n): return tht(f"HDR1x{n}",[(0,(i-(n-1)/2)*2.54) for i in range(n)],1.7,1.0,2.6,n*2.54+0.1)
POT=tht("Bourns_3296W",[(-2.54,0),(0,0),(2.54,0)],1.6,0.9,9.6,5.0)
TERM=tht("TB2_P5.08",[(0,-2.54),(0,2.54)],2.6,1.4,8.4,11)

W,H=90,70
PL={}   # ref -> (x, y, rotation)
comps=[]
def add(ref,sym,val,nets,fp,x,y,rot=0):
    names=[p for side in gc.SYMS[sym][:2] for p,_ in side]
    assert set(names)==set(nets),(ref,set(names)^set(nets))
    comps.append(dict(ref=ref,sym=sym,value=val,nets=nets,fp=fp,sec="SB",uuid=gc.U())); PL[ref]=(x,y,rot)
def R(ref,val,a,b,x,y): add(ref,"R",val,{"1":a,"2":b},R0805,x,y)
def C(ref,val,a,b,x,y): add(ref,"C",val,{"1":a,"2":b},R0805,x,y)

pins="VREF EA+ EA- COMP SS/EN DELAB DELCD DELEF TMIN RT RSUM DCM ADELEF ADEL CS SYNC OUTF OUTE OUTD OUTC OUTB OUTA VDD GND".split()
nets=dict(zip(pins,"VREF EAP EAN COMP SS DELAB DELCD DELEF TMIN RT RSUM DCM GND GND CS SYNC OUTF OUTE OUTD OUTC OUTB OUTA VDDC GND".split()))
add("U11","UCC28950","UCC28950PWR",nets,fplib.TSSOP24(),47,33)
# same values as converter rev G
left=[("C","CREF","1uF","VREF","GND"),("R","R2","2.37k 1%","VREF","EAP"),("R","R1","2.37k 1%","EAP","GND"),("R","R3","2.37k 1%","EAN","GND"),
      ("R","R4","11k 1%","FB","EAN"),("R","R5","13.3k 1%","EAN","COMPZ"),("C","CZ2","33nF","COMPZ","COMP"),("C","CF1","1nF","EAN","COMP"),("C","CSS","150nF","SS","GND")]
left2=[("R","RAB","13k 1%","DELAB","GND"),("R","RCD","13k 1%","DELCD","GND"),("R","REF","20k 1%","DELEF","GND"),("R","RTMIN","24.9k 1%","TMIN","GND"),
       ("R","RT1","60.4k 1%","VREF","RT"),("R","RSUM1","124k 1%","RSUM","GND"),("R","RDCMHI","9.09k 1%","VREF","DCM"),("R","RDCM","1k 1%","DCM","GND")]
for col,x,y0 in ((left,28,17),(left2,35,23)):
    for i,(k,ref,val,a,b) in enumerate(col): (R if k=="R" else C)(ref,val,a,b,*((41.8,27.6) if ref=="CREF" else (x,y0+i*3.6)))
C("CVDD1","1uF 25V","VDDC","GND",56,23); C("CVDD2","100nF","VDDC","GND",51.8,27.1)
for i,n in enumerate("ABCDEF"): R(f"RPD{i+1}","10k",f"OUT{n}","GND",68,22+i*3.6)
R("RLF1","1k","CSIN","CS",57,42); C("CLF","330pF","CS","GND",52.2,39.3)
# supply, enable, test inputs
add("J1","HDR2","SUPPLY 15 V (1=+, 2=GND)",{"1":"VIN","2":"GND"},TERM,8,12)
add("D1","D","B0540W (reverse polarity)",{"A":"VIN","K":"V15"},fplib.SOD_SMA(),18,9)
R("RVDD","10R","V15","VDDC",26,9)
R("RDIS","4.7k","VDDC","DIS",49,50); add("Q11","NMOS_SOT23","2N7002",{"G":"DIS","D":"SS","S":"GND"},fplib.SOT23(),43,50)
add("JP1","HDR2","RUN (fit = enabled)",{"1":"DIS","2":"GND"},header(2),55,54)
add("RV1","POT","10k FB",{"CCW":"GND","W":"FBPOT","CW":"VDDC"},POT,14,60)
add("JP2","HDR3","FB: 1-2 pot; ext on 2",{"1":"FBPOT","2":"FB","3":"GND"},header(3),23,58)
add("RV2","POT","10k CS",{"CCW":"GND","W":"CSPOT","CW":"VREF"},POT,66,60)
add("JP3","HDR3","CS: 1-2 pot; ext on 2",{"1":"CSPOT","2":"CSIN","3":"GND"},header(3),75,56)
R("RLED","2.2k","VREF","LEDA",35,9)
add("D2","LED","Green (VREF up)",{"A":"LEDA","K":"GND"},smd("LED0805",R0805["pads"],3.4,1.9),43.5,9)
add("J3","HDR8","TEST: A B C D E F GND GND",dict(zip("12345678",["OUTA","OUTB","OUTC","OUTD","OUTE","OUTF","GND","GND"])),header(8),80,31)
add("J4","HDR6","TEST: VREF COMP SS CS SYNC GND",dict(zip("123456",["VREF","COMP","SS","CS","SYNC","GND"])),header(6),10,34)

def make_sch(out):
    cfg=dict(name=NAME,title="UCC28950 controller test board",hv=False)
    gc.sch_emit(cfg,comps,out)
    p=f"{out}/{NAME}.kicad_sch"; s=open(p).read()
    s=re.sub(r'\t\(text ".*\n','',s)
    s=s.replace('(sheet_instances','(text "12-16 V only. No power stage. Same controller values as converter rev G." (at 40 12 0) (effects (font (size 1.8 1.8)) (justify left)) (uuid "%s"))\n\t(sheet_instances'%gc.U())
    s=re.sub(r'\(comment 2 "[^"]*"\)','(comment 2 "Controller bench test")',s); open(p,"w").write(s)
    with open(f"{out}/BOM.csv","w") as f:
        f.write("Ref,Value,Footprint\n"+"".join(f'{c["ref"]},"{c["value"]}",{c["fp"]["name"]}\n' for c in comps))

def make_pcb(out):
    import pcbnew as pn
    V=lambda x,y: pn.VECTOR2I(pn.FromMM(x),pn.FromMM(y)); mm=pn.FromMM
    b=pn.BOARD(); ni={}
    ds=b.GetDesignSettings(); nc=ds.m_NetSettings.m_DefaultNetClass
    nc.SetClearance(mm(0.18)); nc.SetTrackWidth(mm(0.22)); nc.SetViaDiameter(mm(0.6)); nc.SetViaDrill(mm(0.3))
    def line(x1,y1,x2,y2,layer,w=0.1,parent=None):
        s=pn.FP_SHAPE(parent) if parent else pn.PCB_SHAPE(b)
        s.SetShape(pn.SHAPE_T_SEGMENT); s.SetStart(V(x1,y1)); s.SetEnd(V(x2,y2)); s.SetLayer(layer); s.SetWidth(mm(w))
        if parent: s.SetLocalCoord(); parent.Add(s)
        else: b.Add(s)
    def text(t,x,y,size=1.0):
        o=pn.PCB_TEXT(b); o.SetText(t); o.SetPosition(V(x,y)); o.SetLayer(pn.F_SilkS)
        o.SetTextSize(V(size,size)); o.SetTextThickness(mm(0.15)); b.Add(o)
    for c in comps:
        x,y,rot=PL[c["ref"]]; d=c["fp"]; f=pn.FOOTPRINT(b); f.SetReference(c["ref"]); f.SetValue(c["value"])
        f.SetFPID(pn.LIB_ID("testboard",d["name"])); f.SetPosition(V(x,y)); f.Value().SetVisible(False)
        r=f.Reference(); r.SetTextSize(V(0.8,0.8)); r.SetTextThickness(mm(0.12))
        num2net={num:c["nets"][p] for side in gc.SYMS[c["sym"]][:2] for p,num in side}
        for num,px,py,w,h,shape,drill in d["pads"]:
            p=pn.PAD(f); p.SetNumber(num); p.SetSize(V(w,h))
            if drill:
                p.SetAttribute(pn.PAD_ATTRIB_PTH); p.SetShape(pn.PAD_SHAPE_CIRCLE); p.SetDrillSize(V(drill,drill)); p.SetLayerSet(p.PTHMask())
            else:
                p.SetAttribute(pn.PAD_ATTRIB_SMD); p.SetShape(pn.PAD_SHAPE_ROUNDRECT); p.SetRoundRectRadiusRatio(0.25); p.SetLayerSet(p.SMDMask())
            p.SetPosition(V(x+px,y+py)); p.SetPos0(V(px,py))
            n=num2net[num]
            if n not in ni: ni[n]=pn.NETINFO_ITEM(b,n); b.Add(ni[n])
            p.SetNet(ni[n])
            if (c["ref"],num) in (("U11","24"),("CLF","2")): p.SetZoneConnection(pn.ZONE_CONNECTION_FULL)
            f.Add(p)
        x1,y1,x2,y2=d["crt"]
        for a in ((x1,y1,x2,y1),(x2,y1,x2,y2),(x2,y2,x1,y2),(x1,y2,x1,y1)):
            line(x+a[0],y+a[1],x+a[2],y+a[3],pn.F_CrtYd,0.05,f)
        if d["name"]=="R0805":
            r.SetTextSize(V(0.8,0.8)); r.SetTextThickness(mm(0.1)); r.SetHorizJustify(pn.GR_TEXT_H_ALIGN_LEFT); r.SetPosition(V(x+1.85,y))
        else: r.SetPosition(V(x,y+y1-0.7))
        b.Add(f)
    for a in ((0,0,W,0),(W,0,W,H),(W,H,0,H),(0,H,0,0)): line(*a,pn.Edge_Cuts)
    text("UCC28950 TEST BOARD  -  12 to 16 V ONLY",55,4,1.4)
    for t,x,y in (("+15V",8,4),("GND",8,20.5),("A",85,22.1),("B",85,24.6),("C",85,27.2),("D",85,29.7),("E",85,32.2),("F",85,34.8),("G",85,37.3),("G",85,39.9),
                  ("VREF",4.5,27.7),("COMP",4.5,30.2),("SS",5,32.7),("CS",5,35.3),("SYNC",4.5,37.8),("GND",4.8,40.3),("RUN",60,54),("FB",18,52),("CS IN",70,50)):
        text(t,x,y,0.8)
    # polarity bars at the cathodes: D1 pad 2, D2 pad 1
    line(21.6,7.9,21.6,10.1,pn.F_SilkS,0.3); line(41.6,7.9,41.6,10.1,pn.F_SilkS,0.3)
    text("K",22.4,7.2,0.8); text("K",41.0,6.8,0.8)
    pn.SaveBoard(f"{out}/{NAME}.kicad_pcb",b)
    assert pn.ExportSpecctraDSN(b,f"{out}/{NAME}.dsn")

def sexp(text):
    stack=[[]]
    for t in re.findall(r'\(|\)|"[^"]*"|[^\s()]+',text.replace('(string_quote ")','')):
        if t=="(": stack.append([])
        elif t==")": x=stack.pop(); stack[-1].append(x)
        else: stack[-1].append(t.strip('"'))
    return stack[0][0]
def find(node,key):
    if isinstance(node,list):
        if node and node[0]==key: yield node
        for c in node: yield from find(c,key)

def import_ses(pn,b,path):   # KiCad 7 cannot import a session without its GUI
    routes=next(find(sexp(open(path).read()),"routes"))
    unit,per=next(find(routes,"resolution"))[1:]; assert unit=="um"
    k=1000.0/float(per)                      # to KiCad nm
    P=lambda x,y: pn.VECTOR2I(int(round(float(x)*k)),int(round(-float(y)*k)))
    for net in find(routes,"net"):
        n=b.FindNet(net[1]); assert n,net[1]
        for w in find(net,"wire"):
            p=next(find(w,"path")); layer=pn.F_Cu if p[1]=="F.Cu" else pn.B_Cu; xy=p[3:]
            for i in range(0,len(xy)-2,2):
                t=pn.PCB_TRACK(b); t.SetStart(P(xy[i],xy[i+1])); t.SetEnd(P(xy[i+2],xy[i+3]))
                t.SetWidth(int(round(float(p[2])*k))); t.SetLayer(layer); t.SetNet(n); b.Add(t)
        for v in find(net,"via"):
            o=pn.PCB_VIA(b); o.SetPosition(P(v[2],v[3])); o.SetWidth(pn.FromMM(0.6)); o.SetDrill(pn.FromMM(0.3)); o.SetNet(n); b.Add(o)

def finish(out):
    import pcbnew as pn
    mm=pn.FromMM; V=lambda x,y: pn.VECTOR2I(mm(x),mm(y))
    path=f"{out}/{NAME}.kicad_pcb"; b=pn.LoadBoard(path)
    import_ses(pn,b,f"{out}/{NAME}.ses")
    gnd=b.FindNet("GND")
    for layer in (pn.F_Cu,pn.B_Cu):
        z=pn.ZONE(b); z.SetLayer(layer); z.SetNet(gnd); o=z.Outline(); o.NewOutline()
        for x,y in ((0.5,0.5),(W-0.5,0.5),(W-0.5,H-0.5),(0.5,H-0.5)): o.Append(mm(x),mm(y))
        z.SetLocalClearance(mm(0.25)); z.SetMinThickness(mm(0.2)); z.SetIslandRemovalMode(pn.ISLAND_REMOVAL_MODE_ALWAYS); b.Add(z)
    pn.ZONE_FILLER(b).Fill(b.Zones()); pn.SaveBoard(path,b)
    b=pn.LoadBoard(path); pn.WriteDRCReport(b,f"{out}/DRC.txt",pn.EDA_UNITS_MILLIMETRES,True)
    g=f"{out}/gerbers"; os.makedirs(g,exist_ok=True)
    pc=pn.PLOT_CONTROLLER(b); po=pc.GetPlotOptions(); po.SetOutputDirectory(g); po.SetUseGerberProtelExtensions(True); po.SetSubtractMaskFromSilk(True)
    for layer,tag in ((pn.F_Cu,"F_Cu"),(pn.B_Cu,"B_Cu"),(pn.F_Mask,"F_Mask"),(pn.B_Mask,"B_Mask"),(pn.F_SilkS,"F_Silk"),(pn.F_Paste,"F_Paste"),(pn.Edge_Cuts,"Edge")):
        pc.SetLayer(layer); pc.OpenPlotfile(tag,pn.PLOT_FORMAT_GERBER,tag); pc.PlotLayer()
    pc.ClosePlot()
    dw=pn.EXCELLON_WRITER(b); dw.SetFormat(True); dw.SetOptions(False,False,V(0,0),False); dw.CreateDrillandMapFilesSet(g,True,False)

if __name__=="__main__":
    {"sch":make_sch,"pcb":make_pcb,"finish":finish}[sys.argv[1]](sys.argv[2])
