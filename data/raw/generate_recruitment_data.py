"""Generates SIMULATED recruitment data for a practice funnel-analytics project.
All values are randomly generated. Patterns in the data come from the settings below."""
import numpy as np, pandas as pd
rng = np.random.default_rng(42)

roles = {"Data Analyst":"Analytics","Business Analyst":"Analytics","Software Engineer":"Engineering",
         "QA Engineer":"Engineering","Sales Executive":"Sales","Account Manager":"Sales",
         "HR Executive":"HR","Finance Analyst":"Finance","Support Associate":"Operations"}
managers = ["Mgr_A","Mgr_B","Mgr_C","Mgr_D","Mgr_E","Mgr_F"]
recruiters = {"R1":1.15,"R2":1.0,"R3":0.85,"R4":1.05}          # recruiter quality
sources = {"Referral":(0.18,1.5),"Job Portal":(0.30,0.8),"Campus":(0.12,1.0),
           "LinkedIn":(0.22,1.1),"Company Website":(0.13,0.9),"Agency":(0.05,1.2)}
reasons = ["Salary too low","Role not motivating","Relocation","Accepted another offer",
           "Long hiring process","Employer brand","Too much travel"]
rw = [.2,.17,.14,.22,.13,.07,.07]
stages = ["Applied","Screened","Submitted to Manager","Manager Accepted","Interviewed","Offer Made"]
base = [0.55,0.6,0.7,0.9,0.5]   # prob of passing to next stage

# ---- requisitions ----
nreq = 160
req = pd.DataFrame({
  "requisition_id":[f"REQ{1000+i}" for i in range(nreq)],
  "job_role":rng.choice(list(roles),nreq),
  "hiring_manager":rng.choice(managers,nreq),
  "req_approved_date":pd.to_datetime("2025-01-01")+pd.to_timedelta(rng.integers(0,330,nreq),unit="D"),
  "position_type":rng.choice(["Replacement","Net New Growth"],nreq,p=[.68,.32]),
  "status":rng.choice(["Filled","Cancelled"],nreq,p=[.84,.16])})
req["department"]=req.job_role.map(roles)

# ---- candidates ----
rows=[]; cid=1
src_names=list(sources); src_p=[sources[s][0] for s in src_names]
for _,r in req.iterrows():
    n = int(rng.integers(10,28)) if r.status=="Filled" else int(rng.integers(4,12))
    cands=[]
    for _ in range(n):
        s=rng.choice(src_names,p=src_p); rec=rng.choice(list(recruiters))
        mult=sources[s][1]*(recruiters[rec] if True else 1)
        far=0
        for k,p in enumerate(base):
            if rng.random()<min(p*(mult if k>=1 else 1),0.95): far=k+1
            else: break
        cands.append(dict(src=s,rec=rec,far=far))
    if r.status=="Filled":
        if not any(c["far"]==5 for c in cands):
            c=cands[rng.integers(0,n)]; c["far"]=5
        offers=[c for c in cands if c["far"]==5]; rng.shuffle(offers); hired=None
        for i,c in enumerate(offers):
            if rng.random()<0.75 or i==len(offers)-1: hired=c; break
            c["declined"]=True
        for c in offers:
            if c is not hired and not c.get("declined"): c["far"]=4; c["late_reject"]=True
        if hired: hired["hired"]=True
    for c in cands:
        a=r.req_approved_date+pd.Timedelta(days=int(rng.integers(1,40)))
        d={"Applied":a}; t=a
        gaps=[(1,5),(1,4),(1,6),(3,10),(2,8)]
        for k in range(1,c["far"]+1):
            t=t+pd.Timedelta(days=int(rng.integers(*gaps[k-1]))); d[stages[k]]=t
        status,reason,acc,join="Rejected",None,None,None
        if r.status=="Cancelled": status="Req Cancelled"
        elif c.get("hired"):
            status="Hired"; acc=t+pd.Timedelta(days=int(rng.integers(1,7)))
            join=acc+pd.Timedelta(days=int(rng.integers(15,60)))
        elif c.get("declined"): status="Withdrawn"; reason=rng.choice(reasons,p=rw)
        elif c["far"]<5 and not c.get("late_reject") and rng.random()<0.08: status="Withdrawn"; reason=rng.choice(reasons,p=rw)
        rows.append({"candidate_id":f"C{cid:05d}","requisition_id":r.requisition_id,"recruiter":c["rec"],
          "source":c["src"],"application_date":d["Applied"],"screening_date":d.get("Screened"),
          "submitted_to_manager_date":d.get("Submitted to Manager"),"manager_accepted_date":d.get("Manager Accepted"),
          "interview_date":d.get("Interviewed"),"offer_date":d.get("Offer Made"),"offer_accepted_date":acc,
          "joining_date":join,"furthest_stage":stages[c["far"]],"final_status":status,"withdrawal_reason":reason})
        cid+=1
df=pd.DataFrame(rows)

# ---- realistic mess for the cleaning step ----
df=pd.concat([df,df.sample(40,random_state=1)],ignore_index=True)           # duplicates
alt={"LinkedIn":["Linkedin","LINKEDIN ","linkedin"],"Referral":["referral","Referral "],"Job Portal":["job portal","Job portal"]}
for i in rng.choice(df.index,120,replace=False):
    s=df.at[i,"source"]
    if s in alt: df.at[i,"source"]=rng.choice(alt[s])
df.loc[rng.choice(df.index,35,replace=False),"source"]=None                 # missing source
for c in ["application_date","screening_date","submitted_to_manager_date","manager_accepted_date","interview_date","offer_date","offer_accepted_date","joining_date"]:
    df[c]=pd.to_datetime(df[c]).dt.strftime("%Y-%m-%d")
for i in rng.choice(df.index[df.application_date.notna()],15,replace=False):  # wrong date format
    df.at[i,"application_date"]=pd.to_datetime(df.at[i,"application_date"]).strftime("%d-%m-%Y")
df=df.sample(frac=1,random_state=3).reset_index(drop=True)

req["req_approved_date"]=req.req_approved_date.dt.strftime("%Y-%m-%d")
req=req[["requisition_id","job_role","department","hiring_manager","req_approved_date","position_type","status"]]
df.to_csv("candidates.csv",index=False); req.to_csv("requisitions.csv",index=False)
print(len(df),"candidate rows;",len(req),"requisitions")
