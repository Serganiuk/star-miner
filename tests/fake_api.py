"""Made-up answers in the same shape as the real APIs. For tests only, never published."""
import re
ORES=[("Agricium (Ore)",4000,.5,350,7.2,"Ship",9718),("Quantainium (Raw)",3170,.9,900,1.2,"Ship",160000),("Gold (Ore)",3600,.4,300,19.3,"Ship",33000),("Aluminum (Ore)",4285,-.4,0,2.7,"Ship",1500),("Hadanite",None,0,0,1.2,"FPS",275000)]+[(f"Testium{i} (Ore)",5000+i*37,.1*(i%8),i*40,3.0,"Ground Vehicle" if i==3 else "Ship",1000+i*900) for i in range(20)]
SYS=["Stanton System","Pyro System","Nyx System"]
LOC=[dict(uuid=f"loc{i}",name=("ARC L3" if i==0 else "Daymar" if i==1 else f"Stanton I: Mining Base #T{i}" if i<20 else f"Test Moon {i}"),system=SYS[0 if i<20 else i%3],type="Asteroid" if i<20 and i!=1 else "Moon",parent_name="Stanton") for i in range(45)]
def mat(o,a,b,q,w): return dict(name=o[0],quality_min=q,quality_max=w,min_percentage=a,max_percentage=b,instability=o[3],resistance=o[2])
def fake(url):
    if "uexcorp" in url:
        r=url.split("/2.0/")[1]; ok=lambda d:{"status":"ok","data":d}
        if r=="commodities":
            out=[]
            for i,o in enumerate(ORES):
                gem="(" not in o[0]; out.append(dict(id=i*2+2,id_parent=0 if gem else i*2+1,name=o[0],is_raw=1,kind="Mineral"))
                if not gem: out.append(dict(id=i*2+1,id_parent=i*2+2,name=re.sub(r" \(.*","",o[0]),is_raw=0,kind="Metal",is_volatile_qt=int("Quant" in o[0])))
            return ok(out)
        if r=="terminals": return ok([dict(id=i,name=f"Terminal {i}",displayname=f"Test Station {i}",star_system_name=SYS[i%3][:-7],planet_name="Hurston",is_available_live=int(i!=7),is_refinery=int(i<9),type="commodity",id_orbit=i%9+1,is_auto_load=1,space_station_name=f"Station {i}",max_container_size=16) for i in range(1,61)])
        T=1798300000
        if r=="commodities_raw_prices_all": return ok([dict(id_commodity=i*2+2,id_terminal=t,price_sell=o[6]*.4+t,date_modified=T-t*86400*9) for i,o in enumerate(ORES) if "(" in o[0] for t in range(1,9)])
        if r=="commodities_prices_all": return ok([dict(id_commodity=i*2+(1 if "(" in o[0] else 2),id_terminal=t,price_sell=o[6]+t*11,scu_sell=5,price_buy=o[6]*.5 if t%3==0 else 0,scu_buy=40,status_buy=7,status_sell=1,date_modified=T-t*86400*4) for i,o in enumerate(ORES) for t in range(5,55)])
        if r=="refineries_yields": return ok([dict(id_commodity=i*2+2,id_terminal=t,value=t-4) for i,o in enumerate(ORES) if "(" in o[0] for t in range(1,9)])
        if r=="items_prices_all": return ok([dict(item_name=n,item_uuid=None,id_terminal=t,price_buy=p,terminal_name="x") for n,t,p in [("Helix I Mining Laser",3,58000),("Helix I Mining Laser",4,50000),("Surge Module",3,4000),("Sabir",3,13815)]])
        if r=="refineries_methods": return ok([dict(name="Dinyx Solventation",rating_yield=3,rating_cost=1,rating_speed=1)])
        if r=="vehicles": return ok([dict(name=f"Ship{i}",scu=i*10,is_spaceship=1,is_concept=int(i==5),pad_type="S",container_sizes="1,2,4") for i in range(1,30)])
        if r=="jump_points": return ok([dict(id_orbit_origin=1,star_system_origin_name="Stanton",id_orbit_destination=2,star_system_destination_name="Pyro")])
        if r.startswith("orbits_distances"): return ok([dict(id_orbit_origin=1,id_orbit_destination=4,distance="42")])
        if r=="game_versions": return ok(dict(live="5.0.0"))
    if "sccargodeck" in url: return dict(commodities=[dict(commodity="Gold",medianBuy=100,medianSell=200,changePct=1,volatilityPct=2,playerScans=3)])
    if "/vehicles?" in url: return dict(data=[dict(name="Ship1",quantum=dict(quantum_speed=5e8,quantum_spool_time=9))],meta=dict(last_page=1))
    if "sc-trade.tools" in url: return dict(content=[],page=dict(totalPages=1))
    if "/commodities?" in url:
        return dict(data=[dict(uuid=f"ore{i}",name=o[0],tier="common",signature=o[1],resistance=o[2],instability=o[3],density_g_per_cc=o[4],methods=[o[5]],systems=SYS,locations=LOC) for i,o in enumerate(ORES)],meta=dict(last_page=1))
    m=re.search(r"/commodities/ore(\d+)",url)
    if m:
        j=int(m[1]);o=ORES[j];bare=lambda n:re.sub(r" \(.*","",n);q=lambda o,a,b,q1,q2:dict(mat(o,a,b,q1,q2),quality_mean=q1,quality_stddev=70,quality_quantized_values=[q1+60,q2])
        r=dict(label=bare(o[0]),resource_kind="mineable",group_name="FPS_Mineables" if o[5]=="FPS" else "GroundVehicle_Mineables" if o[5]=="Ground Vehicle" else "SpaceShip_Mineables",group_probability_percent=10,clustering=dict(min_size=3,max_size=5),materials=[q(o,24.3,74.3,245,490),q(ORES[3],2.8,6.8,501,1000)],relative_probability_max_percent=28.5-j)
        return dict(data=dict(name=o[0],locations=[dict(l,resources=[r]) for l in LOC]))
    m=re.search(r"/locations/loc(\d+)",url)
    if m:
        l=LOC[int(m[1])]; ship=[dict(name=o[0],tier="common",signature=o[1]-(115 if o[1]==4000 else 0),clustering=dict(min_size=3,max_size=5),materials=[mat(o,24.3,74.3,245,490),mat(ORES[3],2.8,6.8,501,1000)],relative_probability_max_percent=28.5-j) for j,o in enumerate(ORES) if o[5]=="Ship"]
        return dict(data=dict(name=l["name"],version="4.10.3-LIVE",system=l["system"],parent=dict(name="Stanton"),type=dict(name=l["type"]),resources=[dict(mining_type="Ship Mining",resource_kind="mineable",group_probability_max_percent=10,resources=ship),dict(mining_type="FPS Mining",resource_kind="mineable",resources=[dict(name="Hadanite",materials=[mat(ORES[4],90,100,201,1000)],clustering=None,signature=None,relative_probability_max_percent=100)]),dict(resource_kind="salvage",resources=[{}])]))
    sh=dict(purchase=[dict(terminal_name="Refinery Shop",price_buy=2250,starmap_location=dict(system="Pyro"))])
    meta=dict(last_page=1)
    if "WeaponMining" in url:
        L=[("Arbor MH1 Mining Laser",1,117,2340,1,dict(resistance=25,laser_instability=-35,optimal_charge_window_size=40)),("Pitman Mining Laser",1,300,3150,2,dict(resistance=25,laser_instability=35)),("Helix I Mining Laser",1,630,3150,2,dict(resistance=-30,optimal_charge_window_size=-40)),("Arbor MH2 Mining Laser",2,145,2900,2,dict(resistance=25,laser_instability=-35)),("Helix II Mining Laser",2,1232.5,4930,3,dict(resistance=-30,optimal_charge_window_size=-40)),("Hofstede-S2 Mining Laser",2,406,4060,2,dict(resistance=-30,laser_instability=10)),("Arbor MHV Mining Laser",0,.16,.8,None,dict(laser_instability=-40))]
        return dict(data=[dict(name=n,class_name=n,size=s,version="4.10.3-LIVE",mining_laser=dict(laser_power=dict(min=a,max=b),module_slots=k,modifiers=[dict(name=a,display_name=a,value=b) for a,b in m.items()] if "Helix" in n else m,optimal_range=60,maximum_range=180,extraction_throughput=1850),uex_prices=sh) for n,s,a,b,k,m in L]+[dict(name="Arbor MH1 Mining Laser",class_name="X_Test_Active_1",mining_laser=dict(laser_power=dict(max=9)))],meta=meta)
    if "MiningModifier" in url:
        return dict(data=[dict(name=n+" Module",class_name=n,description_data=[dict(name="Extraction Laser Power" if n=="Mod3" else "Mining Laser Power",value="x")],mining_modifier=dict(type=t,item_type="Module",charges=5,duration=60,power_modifier=p,modifier_map=m),uex_prices=sh) for n,t,p,m in [("Brandt","Active",.35,dict(resistance=15.5)),("Surge","Active",.5,dict(resistance=-15,laser_instability=10)),("Deluge","Passive",None,dict(resistance=-15.5)),("Focus III","Passive",-.05,dict(optimal_charge_window_size=40))]+[(f"Mod{i}","Passive",-.02*i,dict(inert_materials=i)) for i in range(22)]],meta=meta)
    if "Mining.Gadget" in url:
        return dict(data=[dict(name=n,class_name=n,classification="Mining.Gadget",mining_modifier=dict(type="Passive",item_type="Gadget",modifier_map=m),uex_prices=sh) for n,m in [("Sabir",dict(resistance=-50,laser_instability=15,optimal_charge_window_size=50)),("BoreMax",dict(resistance=10,laser_instability=-70))]],meta=meta)
    raise KeyError(url)
