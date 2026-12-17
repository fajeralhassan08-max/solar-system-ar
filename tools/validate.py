import json,sys,os
ref=json.load(open(sys.argv[1])); new=json.load(open(sys.argv[2])); repo=sys.argv[3]
from config import ASSET_BASE, PAGE_BASE
errs=[]
assert list(new.keys())==list(ref.keys()), (new.keys(),ref.keys())
rkeys=list(ref["objects"][0].keys())
types={(o["object_list_id"],o["object_list_version_id"]):set(o["vars"]) for o in ref["objects"]}
btypes={}
for o in ref["objects"]:
    for b in o["behaviours"]: btypes[b["behaviour_list_id"]]=(list(b.keys()),set(b["vars"]))
ids=set(); bids=set()
for o in new["objects"]:
    if list(o.keys())!=rkeys: errs.append(("keys",o["id"]))
    t=(o["object_list_id"],o["object_list_version_id"])
    if t not in types: errs.append(("type",o["id"],t))
    elif set(o["vars"])!=types[t]: errs.append(("vars",o["id"]))
    for k in rkeys:
        if type(o[k])!=type(ref["objects"][1][k]) and not (isinstance(o[k],(int,float)) and isinstance(ref["objects"][1][k],(int,float))): errs.append(("vtype",o["id"],k))
    if o["id"] in ids: errs.append(("dup",o["id"]))
    ids.add(o["id"])
    u=o["vars"].get("url")
    if u:
        p=os.path.join(repo,"assets",u[len(ASSET_BASE)+1:])
        if not u.startswith(ASSET_BASE) or not os.path.isfile(p): errs.append(("url",u))
    for b in o["behaviours"]:
        if b["behaviour_list_id"] not in btypes: errs.append(("btype",b["id"]))
        else:
            ks,vs=btypes[b["behaviour_list_id"]]
            if list(b.keys())!=ks or set(b["vars"])!=vs: errs.append(("bshape",b["id"]))
        if b["page_object_id"]!=o["id"] or b["source_page_object_id"]!=o["id"]: errs.append(("bref",b["id"]))
        if b["id"] in bids: errs.append(("bdup",b["id"]))
        bids.add(b["id"])
        if b["behaviour_list_id"]==1:
            if not b["vars"]["url"].startswith(PAGE_BASE+"#"): errs.append(("link",b["vars"]["url"]))
used={o["vars"]["url"].rsplit("/",1)[1] for o in new["objects"] if "url" in o["vars"]}
for d in ("models","img"):
    for f in os.listdir(os.path.join(repo,"assets",d)):
        if f not in used: errs.append(("unused",f))
hashes=sorted({b["vars"]["url"].split("#")[1] for o in new["objects"] for b in o["behaviours"] if b["behaviour_list_id"]==1})
print("objects",len(new["objects"]),"| errors:",errs)
print("link targets:",hashes)
