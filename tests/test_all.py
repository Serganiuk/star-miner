import sys,os,json,tempfile
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));sys.path[:0]=[R+"/scripts",R+"/helper",R+"/tests"]
from urllib.parse import unquote
import update,helper
from fake_api import fake
get=lambda u:fake(unquote(u))
out=sys.argv[1]; assert update.main(get,out)==0
d=json.load(open(out)); p=d["prices"]["prices"]
assert p["agricium"]["raw"] and p["agricium"]["ref"] and p["agricium"]["yield"]; assert p["hadanite"]["ref"] and not p["hadanite"]["raw"]
assert "7" not in d["prices"]["terminals"] and len(d["gear"]["lasers"])==7 and len(d["gear"]["modules"])==25 and len(d["gear"]["gadgets"])==2
assert len(d["mining"]["locations"])==45 and len(d["mining"]["rocks"])==24
G={x["n"]:x for k in("lasers","modules","gadgets") for x in d["gear"][k]}
assert G["Helix I"]["mod"]["resistance"]==-30 and [s[2] for s in G["Helix I"]["shops"]]==[50000,58000] and G["Surge"]["shops"] and G["Sabir"]["shops"]
assert G["Mod3"]["power"]==0 and G["Mod3"]["ext"]==-.06 and G["Surge"]["power"]==.5 and G["Mod5"]["mod"]["inert_materials"]==-5
def broken(u):
    if "star-citizen.wiki" in u: raise OSError("down")
    return get(u)
assert update.main(broken,out)==0; d2=json.load(open(out)); assert d2["mining"]==d["mining"] and not d2["sources"]["mining"]["ok"] and d2["sources"]["mining"]["version"]
def down(u): raise OSError("down")
assert update.main(down,out)==1 and json.load(open(out))["prices"]==d2["prices"]
update.main(get,out)
# helper: same message layout as the published reference (field numbers are arbitrary here)
from google.protobuf import descriptor_pb2 as D,descriptor_pool,message_factory
f=D.FileDescriptorProto(name="t.proto",package="sc.game.telemetry.v1",syntax="proto3")
e=f.enum_type.add(name="ActorOperatorMode")
for n,v in (("UNSPECIFIED",0),("SCANNING",6),("MINING",7)): e.value.add(name="ACTOR_OPERATOR_MODE_"+n,number=v)
def msg(n,*fs):
    m=f.message_type.add(name=n)
    for i,(k,t,rep,opt) in enumerate(fs,1):
        x=m.field.add(name=k,number=i,label=3 if rep else 1)
        if t=="s": x.type=9
        elif t=="e": x.type=14;x.type_name=".sc.game.telemetry.v1.ActorOperatorMode"
        else: x.type=11;x.type_name=".sc.game.telemetry.v1."+t
        if opt: m.oneof_decl.add(name="_"+k);x.proto3_optional=True;x.oneof_index=len(m.oneof_decl)-1
msg("LocationName",("id","s",0,0),("display_name","s",0,0));msg("ActorLocation",("hierarchy","LocationName",1,0))
msg("ActorState",("operator_mode","e",0,1),("location","ActorLocation",0,1));msg("ActorFrame",("state","ActorState",0,0))
msg("VehicleState",("name","s",0,0));msg("VehicleFrame",("vehicle","VehicleState",0,0))
msg("Gun",("name","s",0,0));msg("WeaponsFrame",("guns","Gun",1,0))
msg("TelemetryStreamRequest");msg("TelemetryStreamResponse",("weapons","WeaponsFrame",0,0),("vehicle","VehicleFrame",0,0),("actor","ActorFrame",0,0))
s=f.service.add(name="GameTelemetryService");s.method.add(name="TelemetryStream",input_type=".sc.game.telemetry.v1.TelemetryStreamRequest",output_type=".sc.game.telemetry.v1.TelemetryStreamResponse",server_streaming=True)
t=tempfile.mkdtemp();open(t+"/telemetry.binpb","wb").write(D.FileDescriptorSet(file=[f]).SerializeToString());helper.HERE=t
_,Resp=helper.load_stream();m=Resp()
assert helper.read_frame(m)=={"mode":None,"mining":False,"location":[],"vehicle":None,"gear":[]}
m.actor.state.operator_mode=7;m.actor.state.location.hierarchy.add(display_name="Stanton");m.actor.state.location.hierarchy.add(display_name="Daymar");m.vehicle.vehicle.name="MISC Prospector";m.weapons.guns.add(name="Helix I Mining Laser")
r=helper.read_frame(Resp.FromString(m.SerializeToString()));assert r["mining"] and r["location"][-1]=="Daymar" and r["vehicle"]=="MISC Prospector" and r["gear"]==["Helix I Mining Laser"],r
pl=helper.Place(t+"/place.json");fr=lambda loc,go=None:{"location":loc,"vehicle":"x",**({"going":go} if go else {})}
assert pl.now(fr(["Nyx System"]))["place"] is None and pl.now(fr(["Nyx System"],(3,"Keeger Belt")))["place"] is None and pl.now(fr([],(4,"Keeger Belt")))["place"]=="Keeger Belt"
assert pl.now(fr(["Nyx System"]))["place"]=="Keeger Belt" and helper.Place(t+"/place.json").now(fr(["Nyx System"]))["place"]=="Keeger Belt" and pl.now(fr(["Nyx System","Levski"]))["place"] is None
print("updater + helper OK")

# scanner on the screen: pictures drawn here (not the real game font), read with Tesseract instead of the Windows reader
import eyes,pytesseract
from PIL import Image,ImageDraw,ImageFont
assert [eyes.number(x) for x in ("9,000","44O.65","S,120kg","12.4%","MASS","12,5")]==[9000,440.65,5120,12.4,None,12.5]
def ocr(im):
    r=pytesseract.image_to_data(im.convert("L").point(lambda v:255-v),config="--psm 11",output_type=pytesseract.Output.DICT)
    return [(r["text"][i],r["left"][i],r["top"][i],r["width"][i],r["height"][i]) for i in range(len(r["text"])) if r["text"][i].strip()]
F=lambda s:ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",s)
def shot(items,size=(1920,1080)):
    im=Image.new("RGB",size,(12,18,30));q=ImageDraw.Draw(im)
    for x,y,t,s in items: q.text((x,y),t,font=F(s),fill=(255,190,90))
    return im
far=shot([(900,400,"11,655",22),(60,1000,"10,110",22),(1700,60,"SCM 210",20)])
P=[(1300,430,"SCAN RESULTS",24)]+[(1300,470+i*36,a,22) for i,a in enumerate(["AGRICIUM (ORE)","MASS","RESISTANCE","INSTABILITY"])]+[(x,506+i*36,a,20) for i,(x,a) in enumerate([(1555,"9,120"),(1580,"42%"),(1545,"350.25")])]+[(1300,662,"COMPOSITION",22),(1510,662,"24.50 SCU",18)]+[(x,770+i*25,a,15) for i,(b,c) in enumerate([("38.20%","AGRICIUM (ORE)"),("5.10%","ALUMINUM (ORE)"),("56.70%","INERT MATERIALS")]) for x,a in ((1305,b),(1410,c))]  # the proportions of the real panel
L={"location":["Stanton","Unknown rock"]};frames=[None,far,far,far]+[shot(P)]*7
it=iter(frames);db=json.load(open(out))
import types
class Stop(BaseException): pass
def grab():
    try: return next(it)
    except StopIteration: raise Stop
eyes.time=types.SimpleNamespace(time=__import__("time").time,sleep=lambda s:None)
try: eyes.watch(L,lambda:db,grab,ocr)
except Stop: pass
print({k:L.get(k) for k in("signal","rock","eyes")})
assert L["signal"]["sig"]==11655 and {"k":"agricium","count":3} in L["signal"]["ores"]
k=L["rock"];assert (k["mass"],k["res"],k["inst"],k["scu"])==(9120,42,350.25,24.5) and k["parts"]==[{"k":"agricium","pct":38.2},{"k":"aluminum","pct":5.1}],k
# mining mode: small laser and module names in a corner of a 1440p screen, read by themselves and remembered
hud=shot([(1900,1180,"HELIX I",18),(1900,1215,"FOCUS III",18),(1900,1250,"SURGE",18),(200,300,"SPEED 210",20)],(2560,1440))
kept=[];M={"mining":True,"location":[]};it=iter([hud,hud,hud])
try: eyes.watch(M,lambda:db,grab,ocr,remember=kept.append)
except Stop: pass
assert kept==[{"src":"screen","mods":["Focus III","Surge"],"laser":"Helix I"}],(kept,M)
W=lambda *a:[(t,x,y,len(t)*12,20) for x,y,t in a]
assert eyes.read_panel(W((0,0,"MASS"),(200,0,"9,120"),(0,40,"RESISTANCE"),(200,40,"0%"),(0,80,"INSTABILITY"),(200,80,"0.00")),{}) is None  # scan still running
assert eyes.read_panel(W((0,0,"MASS"),(0,40,"RESISTANCE"),(200,40,"30%")),{}) is None  # unsure: say nothing
assert eyes.read_panel(W((0,0,"MASS"),(200,0,"9,120"),(0,40,"RESISTANCE"),(0,80,"INSTABILITY"),(200,80,"219.74")),{})["res"] is None
assert eyes.read_signature(W((0,0,"12,001")),[("a",4000,8)]) is None
GN={k:[x["n"] for x in d["gear"][k]] for k in("lasers","modules")}
assert eyes.read_loadout(W((0,0,"HELIX I"),(0,40,"SURGE"),(0,80,"FOCUS III"),(0,120,"SPEED 210")),GN)=={"lasers":["Helix I"],"modules":["Focus III","Surge"]}
RN={"lasers":["Helix I","Helix II","Hofstede-S1"],"modules":["Focus","Focus II","Focus III","Rieger","Rieger-C2","Rieger-C3","Surge","XTR"]}
assert eyes.read_loadout(W((0,0,"HOFSTEDE-S1"),(0,40,"RIEGER-C3"),(0,80,"FOCUS II")),RN)=={"lasers":["Hofstede-S1"],"modules":["Focus II","Rieger-C3"]}
assert eyes.read_loadout(W((0,0,"MASS 9,120"),(0,40,"OPTIMAL")),RN) is None
print("screen reader OK")

import threading,urllib.request,urllib.error
helper.HERE=t; os.makedirs(t+"/site",exist_ok=True)
import shutil;shutil.copytree(R+"/site",t+"/site",dirs_exist_ok=True)
W2=helper.Web;W2.key="secret";W2.site_url="https://x.github.io/star-miner/"
srv=helper.ThreadingHTTPServer(("0.0.0.0",0),W2);threading.Thread(target=srv.serve_forever,daemon=True).start();port=srv.server_port
def req(host,path,h={}):
    try:
        with urllib.request.build_opener(urllib.request.ProxyHandler({})).open(urllib.request.Request(f"http://{host}:{port}{path}",headers=h),timeout=5) as r: return r.status,dict(r.headers),r.read()
    except urllib.error.HTTPError as e: return e.code,dict(e.headers),b""
import subprocess;ip=(subprocess.run(["hostname","-I"],capture_output=True,text=True).stdout.split() or ["127.0.0.1"])[0]
assert req("127.0.0.1","/live")[0]==200 and req("127.0.0.1","/live",{"Host":"evil.example"})[0]==403
if not ip.startswith("127."):
    assert req(ip,"/live")[0]==403 and req(ip,"/?k=wrong")[0]==403
    r=req(ip,"/?k=secret");assert r[0]==200 and "star_miner=secret" in r[1]["Set-Cookie"]
    assert req(ip,"/live",{"Cookie":"star_miner=secret"})[0]==200 and b"k=secret" in req(ip,"/manifest.webmanifest",{"Cookie":"star_miner=secret"})[2]
    print("iPad link OK",)
assert req("127.0.0.1","/../telemetry.binpb")[0]==404
assert helper.support_url()=="";open(t+"/site/support.json","w").write('{"url":"javascript:x"}');assert helper.support_url()==""
open(t+"/site/support.json","w").write('{"url":"https://example.org/x"}');assert helper.support_url()=="https://example.org/x"
helper.CFG=t+"/fit.json";c={};helper.live["vehicle"]="MISC Prospector"
helper.remember(c,{"laser":"Helix I","mods":["Surge"]});helper.remember(c,{"mods":["Focus III"]})
assert json.load(open(helper.CFG))["fits"]=={"MISC Prospector":{"laser":"Helix I","mods":["Focus III"]}}
print("web OK")

from unittest.mock import MagicMock
tk=MagicMock();tk.Tk.return_value.winfo_fpixels.return_value=96.0;tk.TclError=RuntimeError;tk.Tk.return_value.after=lambda *a:None;box=tk.Frame.return_value;box.winfo_ismapped.return_value=False;tk.Entry.return_value.get.return_value=" abc "
qr=MagicMock();qr.QRCode.return_value.get_matrix.return_value=[[True,False]]*2
sys.modules.update(tkinter=tk,qrcode=qr);helper.CFG=t+"/cfg.json";cfg={}
helper.window(cfg,"http://x");tk.Entry.return_value.bind.call_args[0][1]();assert cfg["pass"]=="abc" and json.load(open(helper.CFG))["pass"]=="abc"
live0=helper.live;assert set(live0["show"])==set(helper.KEYS) and all(live0["show"][k]!=(k in helper.OFF) for k in helper.KEYS);live0["show"].update(eyes=True,scan=True)
boxes=[c.kwargs["command"] for c in tk.Checkbutton.call_args_list];assert len(boxes)==len(helper.KEYS)==21
tk.BooleanVar.return_value.get.return_value=False
live0["rock"]={"mass":1};boxes[helper.KEYS.index("eyes")]();boxes[helper.KEYS.index("lan")]();boxes[helper.KEYS.index("sell")]()
assert live0["rock"] is None and json.load(open(helper.CFG))["show"]["sell"] is False
assert json.loads(req("127.0.0.1","/live")[2])["show"]["sell"] is False
if not ip.startswith("127."): assert req(ip,"/?k=secret")[0]==403  # iPad access switched off
eyes.watch(live0,lambda:db,lambda:1/0,ocr,once=True);assert live0["eyes"]=="off"
assert req("127.0.0.1","/show")[0]==403 and req("127.0.0.1","/quit")[0]==403  # a web page cannot do it
assert b"false" in req("127.0.0.1","/show",{"X-Star-Miner":"1"})[2]
threading.Timer(.4,lambda:helper.front.update(done=__import__("time").time()+1)).start();assert b"true" in req("127.0.0.1","/show",{"X-Star-Miner":"1"})[2]
print("window and switches OK")

eyes.save_check(shot(P),ocr,{"mode":"MINING","show":{}},t);x=open(t+"/StarMiner-check/StarMiner-check.txt").read();assert "RESISTANCE" in x and os.path.getsize(t+"/StarMiner-check/StarMiner-check.png")>1000
import socket as sk
helper.PORT=port;assert helper.already_running();s0=sk.socket();s0.bind(("127.0.0.1",0));helper.PORT=s0.getsockname()[1];assert not helper.already_running()
print("home use OK")

import http.client
hc=http.client.HTTPConnection("127.0.0.1",port,timeout=5);t0=time_=__import__("time").time()
for i in range(30): hc.request("GET","/live");assert hc.getresponse().read()
hc.request("GET","/data/db.json",headers={"Accept-Encoding":"gzip"});z=hc.getresponse();b=z.read();assert z.getheader("Content-Encoding")=="gzip"
hc.request("GET","/img/r-gold.webp");z=hc.getresponse();z.read();assert "max-age" in z.getheader("Cache-Control")
assert req("127.0.0.1","/live")[2].find(b'"now"')>0 and __import__("time").time()-t0<3
if not ip.startswith("127."): helper.live["show"]["lan"]=True;assert req(ip,"/icon-192.png")[0]==200 and req(ip,"/index.html")[0]==403
print("iPad speed OK")

RO={"torite":"Torite","lindinium":"Lindinium","gold":"Gold","ice":"Ice","iron":"Iron","tin":"Tin"}
assert eyes.read_names(W((500,300,"TORITE"),(500,330,"15.2km"),(900,500,"LlNDINIUM"),(1050,500,"15.4"),(1110,500,"km")),RO)==[("torite",15200),("lindinium",15400)]
assert eyes.read_names(W((0,0,"SELLING"),(120,0,"GOLD"),(200,0,"CHEAP"),(300,0,"TODAY")),RO)==[] and eyes.read_names(W((0,0,"SELLING"),(120,0,"TORITE"),(240,0,"AND"),(300,0,"GOLD")),RO)==[]
v=shot([(1500,500,"TORITE",20),(1500,528,"15.2 km",18),(900,820,"LINDINIUM",20),(900,848,"15.4 km",18),(80,1300,"SCM 210",20)],(2560,1440))
D2=json.load(open(R+"/site/data/db.json"));Q={"location":["Nyx"]};it=iter([v]*5)
try: eyes.watch(Q,lambda:D2,grab,ocr)
except Stop: pass
assert len(Q["contacts"])==1 and Q["contacts"][0]["k"] in ("lindinium","torite") and 15000<Q["contacts"][0]["m"]<16000,Q  # only the one nearest to the crosshair
# the real mining screen (3440x1440): the laser table repeats RESISTANCE, the cargo list repeats ore names, stars are dots
HUD=W((1080,1160,"FRACTURE"),(1190,1160,"PWR"),(1260,1160,"119"),(1080,1185,"RESISTANCE"),(1260,1185,"70"),(1080,1210,"INSTABILITY"),(1260,1210,"100"),(2090,1070,"CARGO"),(2085,1140,"13.58"),(2150,1140,"SCU"),(2200,1140,"BEXALITE"),(2320,1140,"(RAW)"),(2400,1140,"382"),(2085,1170,"0.93"),(2150,1170,"SCU"),(2200,1170,"IRON"),(2280,1170,"(ORE)"))
AIM=W((1610,880,"LINDINIUM"),(1730,880,"(ORE)"),(1660,905,"135.2m"),(1640,560,"FRACTURE"),(1750,560,"MODE"))
RB={**RO,"bexalite":"Bexalite"}
assert eyes.read_names(HUD+AIM,RB)==[("lindinium",135.2)],eyes.read_names(HUD+AIM,RB)
assert eyes.read_names(W((1610,880,"LINDINIUM(ORE)")),RB)==[("lindinium",None)] and not eyes.label_boxes(eyes.own_panels(HUD))
SC=W((2130,1160,"MASS"),(2290,1160,"15835"),(2130,1185,"RESISTANCE"),(2290,1185,"45%"),(2130,1210,"INSTABILITY"),(2290,1210,"312.50"),(2130,1240,"31.4%"),(2210,1240,"LINDINIUM"))
SC=[(w,x,y-450,a,b) for w,x,y,a,b in SC]+[("-",2270,718,5,5)]
r=eyes.read_panel(HUD+SC,RB);assert (r["mass"],r["res"],r["inst"],r["parts"])==(15835,45,312.5,[{"k":"lindinium","pct":31.4}]),r
assert eyes.read_loadout(W((0,0,"RIEGER-C3"),(140,0,"MODULE"),(0,40,"FOCUS"),(80,40,"III"),(130,40,"MODULE"),(0,80,"HELIX"),(80,80,"I"),(100,80,"MINING"),(200,80,"LASER"),(0,120,"FOCUS")),{k:[x["n"] for x in D2["gear"][k]] for k in("lasers","modules")})=={"lasers":["Helix I"],"modules":["Focus III","Rieger-C3"]}
CG=W((2090,1070,"CARGO"),(2200,1070,"25.41"),(2270,1070,"/"),(2300,1070,"48.00"),(2380,1070,"SCU"),(2085,1110,"16.70"),(2155,1110,"SCU"),(2200,1110,"BEXALITE"),(2320,1110,"(RAW)"),(2400,1110,"382"),(2085,1140,"6.86"),(2150,1140,"SCU"),(2200,1140,"INERT"),(2270,1140,"MATERIALS"),(2085,1170,"0.93"),(2150,1170,"SCU"),(2200,1170,"IRON"),(2270,1170,"(ORE)"),(2400,1170,"710"),(2085,1200,"0.92"),(2150,1200,"SCU"),(2200,1200,"GOLD(ORE)"))
c=eyes.read_cargo(CG,RB);assert c=={"total":25.41,"ores":{"bexalite":16.7,"iron":.93,"gold":.92}},c
assert eyes.read_cargo([w for w in CG if w[0]!="16.70"],RB) is None  # a line is missing: do not trust it
import ledger
B=ledger.Ledger(t0_:=t+"/hist.json");H=lambda tot,**o:{"total":tot,"ores":o}
B.playing(1000);assert not B.put("P",H(5,iron=5),1001) and B.data["sessions"][-1]["ores"]=={}  # what lay in the hold before is not counted
assert B.put("P",H(9,iron=5,gold=4),1060) and not B.put("P",H(9,iron=50,gold=4),1070)  # a misread number is refused
B.put("P",H(0),1080);assert B.put("P",H(2,gold=2),1090) and B.data["sessions"][-1]["ores"]=={"gold":6}  # selling takes nothing away
B.playing(1150);assert len(B.data["sessions"])==1;B.playing(1300);assert len(B.data["sessions"])==2  # the game was closed: a new session
assert ledger.Ledger(t0_).data["sessions"][0]["ores"]=={"gold":6}
U=ledger.Ledger(t+"/add.json");assert U.add({"torite":38.7},"a",100) and not U.add({"torite":38.7},"a",101) and U.add({"torite":1.3,"tungsten":2},"b",102) and U.data["sessions"][-1]["ores"]=={"torite":40.0,"tungsten":2}
assert U.undo(103) and U.data["sessions"][-1]["ores"]=={"torite":38.7} and U.undo(104) and U.data["sessions"][-1]["ores"]=={} and not U.undo(105)
Z=ledger.Fuse();assert Z.hold({"iron":1},0.1) is None;a=Z.hold({"quantainium":3},100);assert a["until"]==1000 and not a["exact"]
Z.clock(["21:30","12:00"],110);assert not Z.state["exact"];Z.clock(["21:22","12:00"],118);assert Z.state["exact"] and abs(Z.state["until"]-1400)<=1;assert Z.hold({"iron":1},200) is None
# the panel exactly as the game wrote it on 27 December 2026
S2=lambda *a:[(t,x,y,int(len(t)*7.5),12) for x,y,t in a]
LN=S2((0,0,"LINDINIUM"),(80,0,"(ORE)"),(0,20,"MASS:"),(200,20,"16782"),(0,40,"RESISTANCE:"),(210,40,"50%"),(0,60,"INSTABILITY:"),(200,60,"219.74"),(90,80,"(IMPOSSIBLE"),(0,100,"COMPOSITION"),(170,100,"16.42"),(210,100,"SCU"),(0,140,"15.06%"),(70,140,"LINpEMUM"),(150,140,"(ORE)"),(200,140,"585"),(0,160,"32.98%"),(70,160,"Linonaun"),(150,160,"(ORE)"),(200,160,"505"),(0,180,"6.08%"),(70,180,"TUNGSTEN"),(150,180,"(ORE)"),(0,200,"44.82%"),(70,200,"INERT"),(130,200,"MATERIALS"))
RT={**RB,"tungsten":"Tungsten"};vv=eyes.Vote();vv.put(eyes.read_panel(LN,RT),1);z=vv.put(eyes.read_panel(LN,RT),2)
assert (z["mass"],z["hard"],z["title"],z["scu"])==(16782,"impossible","lindinium",16.42) and [l["k"] for l in z["lines"]]==["lindinium","lindinium","tungsten","inert"] and abs(sum(l["pct"] for l in z["lines"])-100)<.04,z
ICE=S2((0,0,"RAW"),(40,0,"ICE"),(0,20,"MASS:"),(210,20,"2248"),(0,40,"RESISTANCE:"),(230,40,"O%"),(0,60,"INSTABILITY:"),(220,60,"O.OO"),(90,80,"EASY"),(0,140,"11.51%"),(70,140,"RAW"),(100,140,"ICE"),(0,160,"38.50%"),(70,160,"RAW"),(100,160,"ICE"),(0,180,"49.97%"),(70,180,"INERT"))
z=eyes.read_panel(ICE,RT);assert (z["mass"],z["res"],z["inst"],z["hard"],z["title"])==(2248,0,0,"easy","ice") and z["parts"]==[{"k":"ice","pct":50.01}],z
hh=eyes.Hold();c={"total":25.54,"cap":48.0,"lines":[{"k":k,"scu":v,"q":None} for k,v in (("bexalite",13.56),("inert",6.86),("bexalite",1.29),("bexalite",1.54),("iron",.93),("gold",.88),("gold",.48))]}
hh.put(c,1);hh.put(c,2);z=eyes.add_up(hh.put(c,3));assert z["total"]==25.54 and z["ores"]["bexalite"]==16.39,z
assert {k["k"] for k in d["mining"]["ores"]} and "stileron" not in eyes.here_ores(D2,["Nyx System"]) and [k for k,_,_ in eyes.known(D2,["Nyx System"])[1]].count("stileron")==0
assert eyes.read_signature([("9 6,800",0,0,50,12)],eyes.known(D2,["Nyx System"])[1])["ores"]==[{"k":"lindinium","count":2}]
assert eyes.shares_of(["-30%","52%"])==(52,-30) and eyes.shares_of(["58%"])==(58,None) and eyes.shares_of(["30%","41%"])==(41,-30)
hh=eyes.Hold();c={"total":25.54,"cap":48.0,"lines":[{"k":"bexalite","scu":13.56,"q":302,"f":"RAW"},{"k":"bexalite","scu":1.29,"q":597,"f":"RAW"},{"k":"inert","scu":6.86,"q":None,"f":None}]}
for i in range(3): z=hh.put(c,i)
assert [(l["k"],l["q"]) for l in z["lines"]]==[("bexalite",302),("bexalite",597),("inert",None)],z
z=hh.put({"total":25.54,"cap":48.0,"lines":[]},90);assert len(hh.view(90)["lines"])==3  # nothing disappears while the total stays
assert eyes.cargo_lines(S2((0,0,"CARGO"),(150,0,"48.00"),(200,0,"SCU")),RT) is None
print("ore names on screen OK")

import updater,hashlib,http.server,functools
import zipfile
u=t+"/upd";os.makedirs(u)
def pack(files):
    with zipfile.ZipFile(u+"/app.zip","w") as z:
        for k,v in files.items(): z.writestr(k,v)
    nb=open(u+"/app.zip","rb").read();open(u+"/app.json","w").write(json.dumps(dict(build=9,runtime=1,sha256=hashlib.sha256(nb).hexdigest(),size=len(nb))))
pack({"helper.py":"new","site/index.html":"n"})
hs=http.server.ThreadingHTTPServer(("127.0.0.1",0),functools.partial(type("Q",(http.server.SimpleHTTPRequestHandler,),{"log_message":lambda *a:None}),directory=u));threading.Thread(target=hs.serve_forever,daemon=True).start()
assert updater.base("https://Serganiuk.github.io/star-miner/")=="https://github.com/Serganiuk/star-miner/releases/download/helper/"
os.environ["STAR_MINER_UPDATE_TEST"]="https://evil.example/";assert "evil" not in updater.base("https://a.github.io/b/")
os.environ["STAR_MINER_UPDATE_TEST"]=f"http://127.0.0.1:{hs.server_port}/";updater.check("x",9);assert updater.state["new"]==0;updater.check("x",8);assert updater.state["new"]==9
ap=t+"/P/app";os.makedirs(ap);open(ap+"/helper.py","w").write("old");open(ap+"/gone","w").write("x")
updater.fetch("x",ap+".zip");updater.swap(ap,ap+".zip");assert open(ap+"/helper.py").read()=="new" and not os.path.exists(ap+"/gone");updater.tidy(ap);assert os.listdir(t+"/P")==["app"]
for bad in ({"../evil.txt":"x","helper.py":"n"},{"readme":"x"}):
    pack(bad);updater.fetch("x",ap+".zip")
    try: updater.swap(ap,ap+".zip");assert 0
    except RuntimeError: assert open(ap+"/helper.py").read()=="new" and not os.path.exists(t+"/P/evil.txt")
q=[];updater.run("x",ap,2,lambda:q.append(1));assert updater.state["text"]=="full" and not q
open(u+"/app.zip","ab").write(b"!")
try: updater.fetch("x",ap+".zip");assert 0
except ValueError: assert not os.path.exists(ap+".zip")
def snap(o):
    try:
        with urllib.request.build_opener(urllib.request.ProxyHandler({})).open(urllib.request.Request(f"http://127.0.0.1:{port}/check",data=b"",headers={"Origin":o}),timeout=5) as r: return r.status
    except urllib.error.HTTPError as e: return e.code
assert snap("https://evil.example")==403 and snap(f"http://127.0.0.1:{port}")==200 and helper.live["check"]=="now"
assert req("127.0.0.1","/check.jpg")[0]==200
print("update and iPad snapshot OK")
