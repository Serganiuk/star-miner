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
assert len(d["mining"]["locations"])==45 and len(d["mining"]["rocks"])==25
G={x["n"]:x for k in("lasers","modules","gadgets") for x in d["gear"][k]}
assert G["Helix I"]["mod"]["resistance"]==-30 and [s[2] for s in G["Helix I"]["shops"]]==[50000,58000] and G["Surge"]["shops"] and G["Sabir"]["shops"]
assert G["Mod3"]["power"]==0 and G["Mod3"]["ext"]==-.06 and G["Surge"]["power"]==.5 and G["Mod5"]["mod"]["inert_materials"]==-5
assert all(len(x)==11 and x[10] for r in d["mining"]["rocks"] for x in r["parts"]) and {r["sig"] for r in d["mining"]["rocks"] if r["k"]=="agricium"}=={3885}
H=d["trade"];assert len(H["ships"])==28 and H["ships"][0]["q"]==.5 and [x["g"] for x in H["ships"]].count(0)==1 and H["dist"]=={"1-4":42.0} and "7" not in H["terms"] and H["goods"]["Gold"]["m"][0]==100 and all(len(r)>=5 for g in H["goods"].values() for r in g["buy"]+g["sell"]) and H["goods"]["Gold"]["buy"][0][4]==7
# the second price source: agrees, is newer, is wrong, is far off but confirmed, adds a shop, stands at an unclear place
from datetime import datetime,timezone
NOW=datetime(2026,12,29,tzinfo=timezone.utc);D=int(NOW.timestamp());TM=lambda n,s:{"n":n,"l":n,"s":s,"p":"","r":0}
def two(*reps):
    P={"terminals":{1:TM("Ruin Station","Pyro"),2:TM("Orison","Stanton"),3:TM("Nyx Gateway","Stanton"),4:TM("Nyx Gateway","Pyro")},"prices":{"gold":{"raw":[],"ref":[[1,30000,D-864000,5],[2,28000,D-864000,5],[3,29000,D-864000,1],[4,29000,D-864000,1]]},"tin":{"raw":[],"ref":[[1,4000,D-864000,5]]}}}
    n=update.cross_check(P,lambda u:dict(content=[dict(location=l,transaction=t,commodity=c,price=p,quantity=7,batchId=b,timestamp=datetime.fromtimestamp(D-h*3600,timezone.utc).isoformat()) for l,t,c,p,b,h in reps],page=dict(totalPages=1)),NOW);return n,{(k,x[0]):x[1:] for k in P["prices"] for x in P["prices"][k]["ref"]}
ru="pyro system > pyro > terminus > ruin station";n,z=two((ru,"BUYS","gold",31000,"a",5));assert z["gold",1]==[31000,D-18000,5,1,30000] and n["same"]==1
_,z=two((ru,"BUYS","gold",24000,"a",5));assert z["gold",1]==[24000,D-18000,5,2,30000]
n,z=two((ru,"BUYS","gold",300000,"a",5),(ru,"SELLS","gold",24000,"b",5));assert z["gold",1]==[30000,D-864000,5] and n["refused"]==1
_,z=two((ru,"BUYS","gold",15000,"a",5));assert z["gold",1][0]==30000 and z["gold",1][3:]==[3,15000]
_,z=two((ru,"BUYS","gold",15000,"a",5),(ru,"BUYS","gold",15100,"b",9));assert z["gold",1][0]==15000 and z["gold",1][3:]==[2,30000]
n,z=two(("stanton > crusader > orison","BUYS","tin",4100,"a",5),("nyx gateway","BUYS","gold",25000,"a",5));assert z["tin",2]==[4100,D-18000,0,2,None] and len(z["gold",3])==3 and n["added"]==1
print("two price sources OK")
def broken(u):
    if "star-citizen.wiki" in u: raise OSError("down")
    return get(u)
assert update.main(broken,out)==0; d2=json.load(open(out)); assert d2["mining"]==d["mining"] and not d2["sources"]["mining"]["ok"] and d2["sources"]["mining"]["version"]
assert d2["sources"]["trade"]["ok"] and d2["trade"]["ships"]==d["trade"]["ships"], d2["sources"]["trade"]  # hauling prices do not wait for the Wiki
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
assert helper.read_frame(m)=={"mode":None,"mining":False,"location":[],"vehicle":None,"vclass":None,"gear":[],"fly":None,"uec":None}
m.actor.state.operator_mode=7;m.actor.state.location.hierarchy.add(display_name="Stanton");m.actor.state.location.hierarchy.add(display_name="Daymar");m.vehicle.vehicle.name="MISC Prospector";m.weapons.guns.add(name="Helix I Mining Laser")
r=helper.read_frame(Resp.FromString(m.SerializeToString()));assert r["mining"] and r["location"][-1]=="Daymar" and r["vehicle"]=="MISC Prospector" and r["gear"]==["Helix I Mining Laser"],r
pl=helper.Place(t+"/place.json");fr=lambda loc,go=None:{"location":loc,"vehicle":"x",**({"going":go} if go else {})}
assert pl.now(fr(["Nyx System"]))["place"] is None and pl.now(fr(["Nyx System"],(3,"Keeger Belt")))["place"] is None and pl.now(fr([],(4,"Keeger Belt")))["place"]=="Keeger Belt"
assert pl.now(fr(["Nyx System"]))["place"]=="Keeger Belt" and helper.Place(t+"/place.json").now(fr(["Nyx System"]))["place"]=="Keeger Belt" and pl.now(fr(["Nyx System","Levski"]))["place"] is None
from types import SimpleNamespace as NS  # the flight: where to and how long is left, only while the drive aligns or travels
class Q:
    DESCRIPTOR=NS(fields_by_name={"destination":NS(has_presence=True),"eta_seconds":NS(has_presence=True)});destination=NS(display_name="Everus Harbor");eta_seconds=61.4
    def __init__(s,state,eta=True): s.state,s.e=state,eta
    def HasField(s,n): return n=="destination" or s.e
ch=helper.child
def flight(q):
    V=NS(name="Drake Ironclad");helper.child=lambda m,n:{"VehicleFrame":V,"VehicleState":V,"VehicleQuantumTravel":q}.get(n)
    try: return helper.read_frame(None)
    finally: helper.child=ch
assert flight(Q(4))["fly"]=={"s":4,"to":"Everus Harbor","eta":61} and flight(Q(3,False))["fly"]=={"s":3,"to":"Everus Harbor","eta":None} and flight(Q(5))["fly"] is None
print("updater + helper OK")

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
print("web OK")

from unittest.mock import MagicMock
tk=MagicMock();tk.Tk.return_value.winfo_fpixels.return_value=96.0;tk.TclError=RuntimeError;tk.Tk.return_value.after=lambda *a:None;box=tk.Frame.return_value;box.winfo_ismapped.return_value=False;tk.Entry.return_value.get.return_value=" abc "
qr=MagicMock();qr.QRCode.return_value.get_matrix.return_value=[[True,False]]*2
sys.modules.update(tkinter=tk,qrcode=qr);helper.CFG=t+"/cfg.json";cfg={}
helper.window(cfg,"http://x");tk.Entry.return_value.bind.call_args[0][1]();assert cfg["pass"]=="abc" and json.load(open(helper.CFG))["pass"]=="abc"
live0=helper.live;assert set(live0["show"])==set(helper.KEYS) and all(live0["show"].values())
boxes=[c.kwargs["command"] for c in tk.Checkbutton.call_args_list];assert len(boxes)==len(helper.KEYS)==14
tk.BooleanVar.return_value.get.return_value=False
boxes[helper.KEYS.index("lan")]();boxes[helper.KEYS.index("sell")]()
assert json.load(open(helper.CFG))["show"]["sell"] is False
assert json.loads(req("127.0.0.1","/live")[2])["show"]["sell"] is False
if not ip.startswith("127."): assert req(ip,"/?k=secret")[0]==403  # iPad access switched off
assert req("127.0.0.1","/show")[0]==403 and req("127.0.0.1","/quit")[0]==403  # a web page cannot do it
assert b"false" in req("127.0.0.1","/show",{"X-Star-Miner":"1"})[2]
threading.Timer(.4,lambda:helper.front.update(done=__import__("time").time()+1)).start();assert b"true" in req("127.0.0.1","/show",{"X-Star-Miner":"1"})[2]
print("window and switches OK")

import socket as sk
helper.PORT=port;assert helper.already_running();s0=sk.socket();s0.bind(("127.0.0.1",0));helper.PORT=s0.getsockname()[1];assert not helper.already_running()
print("home use OK")

import http.client
hc=http.client.HTTPConnection("127.0.0.1",port,timeout=5);t0=time_=__import__("time").time()
for i in range(30): hc.request("GET","/live");assert hc.getresponse().read()
hc.request("GET","/data/db.json",headers={"Accept-Encoding":"gzip"});z=hc.getresponse();b=z.read();assert z.getheader("Content-Encoding")=="gzip"
hc.request("GET","/img/r-gold.webp");z=hc.getresponse();z.read();assert z.getheader("Cache-Control")=="private, no-cache" and z.getheader("ETag");hc.request("GET","/img/r-gold.webp",headers={"If-None-Match":z.getheader("ETag")});z=hc.getresponse();assert z.status==304 and not z.read()
assert req("127.0.0.1","/live")[2].find(b'"now"')>0 and __import__("time").time()-t0<3
if not ip.startswith("127."): helper.live["show"]["lan"]=True;assert req(ip,"/icon-192.png")[0]==200 and req(ip,"/index.html")[0]==403
print("iPad speed OK")

import ledger
B=ledger.Ledger(t+"/hist.json");B.playing(1000);assert B.add({"gold":6},"x",1010);B.playing(1050);assert len(B.data["sessions"])==1;B.playing(1300);assert len(B.data["sessions"])==2  # the game was closed: a new session
assert ledger.Ledger(t+"/hist.json").data["sessions"][0]["ores"]=={"gold":6}
U=ledger.Ledger(t+"/add.json");assert U.add({"torite":38.7},"a",100) and not U.add({"torite":38.7},"a",101) and U.add({"torite":1.3,"tungsten":2},"b",102) and U.data["sessions"][-1]["ores"]=={"torite":40.0,"tungsten":2}
assert U.undo(103) and U.data["sessions"][-1]["ores"]=={"torite":38.7} and U.undo(104) and U.data["sessions"][-1]["ores"]=={} and not U.undo(105)
Z=ledger.Fuse();assert Z.hold({"iron":1},0.1) is None;a=Z.hold({"quantainium":3},100);assert a["until"]==1000 and Z.hold({"iron":1},200)==a and Z.hold({"quantainium":1},300)==a
Z.tick(1500);assert Z.state;Z.tick(1700);assert Z.state is None
R=ledger.Trips(t+"/trips.json");g0=dict(op="start",id="a",good="Gold",ship="C2",scu=10,cost=100,plan=50,to="Y",**{"from":"X"})
assert R.do(g0,100) and not R.do(g0,101) and not R.do({**g0,"id":"b"},102) and R.do(dict(op="sold",id="a",got=170),700) and not R.do(dict(op="sold",id="a",got=1),701)
F=ledger.Fixes(t+"/fix.json");assert F.do(dict(key="Gold~12~buy",p=99.5,q=40),500) and F.do(dict(key="Tin~3~sell",p=7,q=None),600)
F=ledger.Fixes(t+"/fix.json");assert F.all=={"Gold~12~buy":dict(p=99.5,q=40,at=500),"Tin~3~sell":dict(p=7.0,q=None,at=600)} and F.do(dict(key="Gold~12~buy",p=None)) and len(F.all)==1
for bad in (dict(key="x"),dict(key="Gold~a~buy",p=1),dict(key="Gold~1~buy",p=-1),dict(key="Gold~1~steal",p=1),{}):
    try: F.do(bad);raise SystemExit("took "+str(bad))
    except (ValueError,KeyError,TypeError): pass
assert update.old_enough({"ok":True,"at":"2026-01-01T00:00:00+00:00"},"2026-01-01T07:00:00+00:00") and not update.old_enough({"ok":True,"at":"2026-01-01T00:00:00+00:00"},"2026-01-01T05:00:00+00:00") and update.old_enough({"ok":False,"at":"2026-01-01T00:00:00+00:00"},"2026-01-01T01:00:00+00:00")
R=ledger.Trips(t+"/trips.json");assert R.runs[0]["got"]==170 and R.runs[0]["end"]==700 and R.do({**g0,"id":"b"},800) and R.do(dict(op="drop",id="b")) and len(R.runs)==1
for bad in ({},{"op":"x","id":"1"},{**g0,"id":"c","cost":"abc"},[]):
    try: R.do(bad);assert 0,bad
    except (ValueError,KeyError,TypeError): pass
print("history OK")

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
        with urllib.request.build_opener(urllib.request.ProxyHandler({})).open(urllib.request.Request(f"http://127.0.0.1:{port}/fuse",data=b"",headers={"Origin":o}),timeout=5) as r: return r.status
    except urllib.error.HTTPError as e: return e.code
assert snap("https://evil.example")==403 and snap(f"http://127.0.0.1:{port}")==200 and helper.live["volatile"] is None
def cors(o):
    with urllib.request.build_opener(urllib.request.ProxyHandler({})).open(urllib.request.Request(f"http://127.0.0.1:{port}/live",headers={"Origin":o}),timeout=5) as r: return r.headers.get("Access-Control-Allow-Origin")
assert cors("https://sc-help.vercel.app")=="https://sc-help.vercel.app" and cors("https://evil.example") is None and cors("https://evil-sc-help.vercel.app") is None
print("update OK")
