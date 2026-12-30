"""Local network inventory and declared topology; never performs discovery."""
from collections import Counter
from ipaddress import ip_address, ip_network
from studio_common import Field, Operation, Report, csv_records, checked_text

COLS=("address","name","role","segment","scope","notes")


def networks(s):
    if not s.strip(): return []
    items=s.split(",")
    if len(items)>128: raise ValueError("Maximum 128 scope networks")
    return [ip_network(i.strip(),strict=True) for i in items]


def assets(path,scope=""):
    scopes=networks(scope);out={}
    for row in csv_records(path,("address","name")):
        raw=checked_text(row["address"],"IP address",64)
        addr=ip_address(raw)
        if getattr(addr,"scope_id",None): raise ValueError("Scoped IPv6 literals are not accepted in inventory")
        key=str(addr)
        if key in out: raise ValueError("Duplicate IP address in inventory")
        segment=ip_network(f"{addr}/{24 if addr.version==4 else 64}",strict=False)
        out[key]={"address":key,"name":checked_text(row["name"],"asset name",150),"role":checked_text(row.get("role",""),"role",100,True),"segment":str(segment),"scope":"Not specified" if not scopes else "In scope" if any(addr.version==n.version and addr in n for n in scopes) else "Outside scope","notes":checked_text(row.get("notes",""),"notes",1000,True)}
    return out


def inventory(v):
    items=assets(v["file"],v["scope"]);rows=list(items.values());segments=Counter(x["segment"] for x in rows)
    edges=[(x["segment"],x["address"],"address grouping") for x in rows]
    return Report("Asset inventory",COLS,rows,{"Assets":len(rows),"Segments":len(segments),"Outside scope":sum(x['scope']=="Outside scope" for x in rows)},dict(segments.most_common(6)),["Address groups are logical IPv4 /24 and IPv6 /64 segments, not observed physical topology. Scope declarations do not establish authorization."],edges,metadata={"scope_declared":bool(v["scope"].strip())})


def topology(v):
    items=assets(v["inventory"]);rows=[];edges=[];seen=set()
    for r in csv_records(v["relations"],("source","target","relationship")):
        a,b=str(ip_address(r["source"])),str(ip_address(r["target"]));kind=checked_text(r["relationship"],"relationship",100)
        if a==b or a not in items or b not in items: raise ValueError("Relationship must link two distinct inventoried addresses")
        key=(a,b,kind)
        if key in seen: raise ValueError("Duplicate relationship")
        seen.add(key);edges.append((a,b,kind));rows.append({"source":a,"target":b,"relationship":kind,"source_name":items[a]["name"],"target_name":items[b]["name"]})
    return Report("Declared network topology",("source","target","relationship","source_name","target_name"),rows,{"Nodes":len(items),"Links":len(rows),"Linked nodes":len({n for a,b,_ in edges for n in (a,b)})},dict(Counter(r["relationship"] for r in rows).most_common(6)),["Links come from imported operator observations; not live discovery. Visual preview shows at most 12 links; full export includes all."],edges)


def compare(v):
    a,b=assets(v["baseline"]),assets(v["current"]);rows=[]
    for addr in sorted(set(a)|set(b),key=lambda x:(ip_address(x).version,int(ip_address(x)))):
        old,new=a.get(addr),b.get(addr)
        if old is None: kind="Added"
        elif new is None: kind="Removed"
        elif old!=new: kind="Changed"
        else: kind="Unchanged"
        rows.append({"address":addr,"change":kind,"old_name":old["name"] if old else "","new_name":new["name"] if new else "","fields_changed":", ".join(k for k in COLS if old and new and old.get(k)!=new.get(k))})
    counts=Counter(r['change'] for r in rows)
    return Report("Inventory drift",("address","change","old_name","new_name","fields_changed"),rows,{"Before":len(a),"After":len(b),"Changed":sum(n for k,n in counts.items() if k!="Unchanged")},dict(counts),["Only supplied snapshots are compared; missing from an inventory does not imply a device is offline."])


def operations(_backend=None):
    return [Operation("Asset inventory","Import CSV, normalize IPv4/IPv6, group logical segments and evaluate declared CIDR scope.",(Field("file","Inventory CSV","file"),Field("scope","Scope CIDRs (comma separated)",optional=True)),inventory),Operation("Topology relationships","Build an evidence-based topology from an inventory and explicit relationship CSV.",(Field("inventory","Inventory CSV","file"),Field("relations","Relationships CSV","file")),topology),Operation("Compare inventories","Identify additions, removals and changed asset attributes between snapshots.",(Field("baseline","Baseline CSV","file"),Field("current","Current CSV","file")),compare)]
