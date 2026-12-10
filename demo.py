"""Fictional demo case."""
def n(i, lane, type_, label, nxt=(), system=""):
    return {"id": i, "lane": lane, "type": type_, "label": label, "system": system,
            "next": [{"to": a, "label": b} for a, b in nxt]}

drivers = [["Governance","Value",18],["Data","Value",18],["Processes","Value",18],["CAPEX","Cost",10],["OPEX","Cost",10],
           ["S/4 roadmap impact","Risk",6],["Delivery & maintainability","Risk",6],["PLM integration","Sustainability",5],
           ["Scalability","Sustainability",5],["Adoption & change","Sustainability",4]]
scores = [([1,4,4],"Only MDG and custom enforce roles"),([2,4,4],"Central validation beyond basic checks"),
          ([1,4,4],"Native lacks multi-step approval"),([5,1,3],"Custom is built from scratch"),([3,2,2],"Licence or custom maintenance"),
          ([5,1,3],"Custom adds critical-path work"),([5,1,4],"Standard product lowers risk"),([3,3,3],"Not relevant for suppliers"),
          ([2,2,4],"Reusable for other domains"),([5,2,2],"New roles and screens")]

DEMO = {
 "minutes": "Buyer: we collect supplier documents by e-mail and save them on SharePoint.\nBuyer: I look for the first free code by hand.\n"
            "Admin: one person enters the IBAN, another verifies it.\nAdmin: activation requests arrive by e-mail and cannot be tracked.",
 "lanes": ["Buyer", "Compliance", "Administration"],
 "nodes": [n("S1",0,"start","New supplier needed",[("S2","")]), n("S2",0,"task","Collect supplier documents",[("S3","")],"E-mail, SharePoint"),
   n("S3",0,"decision","High-risk country?",[("S4","Yes"),("S5","No")]), n("S4",1,"task","Run OFAC screening",[("S5","Cleared")]),
   n("S5",0,"task","Assign code and enter data",[("S6","")],"ERP"), n("S6",0,"task","Request activation",[("S7","")],"E-mail"),
   n("S7",2,"task","Enter bank data",[("S8","")],"ERP"), n("S8",2,"task","Verify bank data",[("S9","")],"ERP"),
   n("S9",2,"end","Supplier active")],
 "issues": [{"kind":"Pain","step":"S2","text":"Documents managed outside the system","quote":"save them on SharePoint"},
   {"kind":"Pain","step":"S5","text":"Supplier code assigned by hand","quote":"first free code by hand"},
   {"kind":"Pain","step":"S6","text":"Requests cannot be tracked","quote":"cannot be tracked"},
   {"kind":"Ambition","step":"S6","text":"One tracked approval workflow","quote":""}],
 "options": ["S/4HANA native", "S/4HANA custom", "S/4HANA MDG"], "drivers": drivers,
 "scenarios": [{"name": "Base case", "rows": [{"scores": s, "rationale": r} for s, r in scores]}],
}
