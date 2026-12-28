"""Every connection in the city, in one table. The city, the map on the storyboard page and check_links.py all read it.
Source: meta-harness docs/technical-design.md, "The canonical meta-harness" diagram and each system's Connections paragraph, at commit a85558657.
Stone aqueducts carry the work. Undersea cables carry model calls (amber) and state and events (violet).
kind: work, model, events. way: 1 one direction, 2 both. ends: the object each end must touch. pts: metres in plan, before the warp."""
def A(id, a, b, label, z, pts, ends, kind="work", way=1, **k): return dict(id=id, a=a, b=b, label=label, z=z, pts=pts, ends=ends, kind=kind, way=way, form="aqueduct", **k)
def K(id, a, b, label, pts, z, ends, kind, n=1, r=.42, way=1, **k): return dict(id=id, a=a, b=b, label=label, pts=pts, z=z, ends=ends, kind=kind, n=n, r=r, way=way, form="cable", **k)
LINKS = [
 # people and work
 A("console-edge","Console","Edge","SIGN IN",4.6,[(-13,-21.6),(-13,-5.6)],("Console desk","Edge gatehouse"),p=5.2,port=0),
 A("cli-edge","Command line","Edge","SIGN IN",4.6,[(12.7,-22.4),(12.7,-5.6)],("Command line stone","Edge gatehouse"),p=5.2,port=0),
 A("edge-planner","Edge","Planner","GOALS AND DECISIONS",14.2,[(-14.5,5.4),(-14.5,61)],("Edge gatehouse","Planner"),deep=(9,29.5)),
 A("edge-chat","Edge","Agent Chat","THREADS AND DECISIONS",14.2,[(-14.5,36.8),(-53,36.8),(-53,54.4)],("aq edge-planner","Agent Chat tiers"),drop=6.6),
 A("edge-tasks","Edge","Task service","REQUESTS",14.2,[(-14.5,36.8),(39.6,36.8),(39.6,58.4)],("aq edge-planner","Task service"),wide=9.4),
 A("edge-scheduler","Edge","Scheduler","REQUESTS",14.2,[(39.6,36.8),(89.4,36.8)],("aq edge-tasks","Scheduler south")),
 A("tracker-watch","Issue tracker","Label watch","ISSUES",10.6,[(-39.4,-10.4),(-39.4,30.6)],("Tracker tower","Watch pedestal"),way=2,deep=(9,29.5)),
 A("watch-planner","Label watch","Planner","ISSUES AND PROGRESS",17.6,[(-26.4,33.4),(-24.9,37.4),(-24.9,63),(-21.8,63)],("Watch","Planner"),way=2,p=24,posts=((-26,34.4,11),)),
 A("config-planner","Configuration","Planner","SETTINGS",9.4,[(-26.4,75.5),(-21.6,75.5)],("Configuration","Planner"),p=4,port=0),
 # control plane and execution
 A("planner-tasks","Planner","Task service","TASKS",14.6,[(21.6,62.4),(41.6,62.4)],("Planner","Task service")),
 *[A(f"tasks-scheduler-{i}","Task service","Scheduler","READY TASKS",28.1,[(45,y),(96.2,y)],("Task service","Scheduler north"),kind="stopped" if i == 1 else "work",roof=True,port=0) for i, y in enumerate((59.8,63.2,66.0))],
 A("scheduler-temporal","Scheduler","Temporal","START · SIGNAL · CANCEL",12.6,[(100.4,63.6),(113.0,63.6),(114.8,68.6)],("Scheduler north","Temporal")),
 A("temporal-worker","Temporal","Run service","STEPS AND RESULTS",12.6,[(114.2,71.0),(108.6,75.4),(108.6,101.6)],("Temporal","Run service link"),way=2),
 A("worker-host","Run service","Code host","CODE · CHECKS · REVIEWS · MERGES",13.6,[(114.6,123.4),(46,123.4),(46,139),(-24.4,139)],("Run service","Code host arch"),way=2,deep_x=(-22.6,-14.8)),
 A("worker-egress","Run service","Egress proxy","WORK AND RESULTS",6.8,[(114.6,126.4),(58.4,126.4),(58.4,174.2),(72,174.2)],("Run service","Egress proxy"),way=2,p=7),
 A("egress-sandboxes","Egress proxy","Sandboxes","WORK AND RESULTS",6.8,[(71,174.2),(83.4,174.2)],("Egress proxy","aq sandbox-main"),way=2,deep_x=(73.6,81.6)),
 A("sandbox-main","Egress proxy","Sandboxes","",6.8,[(83.6,136.4),(83.6,211)],("free","free"),way=2,p=6.5,port=0),
 A("pull-request-road","Code host","Main","THE PULL REQUEST",1.9,[(-26,157.4),(-121,157.4)],("Code host arch","Main plinth"),p=0,port=0),
 A("worker-servers","Run service","Added servers","WORK AND RESULTS",6.8,[(156.6,118),(178.9,118),(178.9,188)],("Run service","aq server-gate-2"),way=2,deep_x=(163,177),p=6.5),
 A("server-gate-1","Run service","Added servers","",6.8,[(178.9,149),(182.8,149)],("aq worker-servers","SERVER 1 gate"),way=2,port=0,p=4),
 A("server-gate-2","Run service","Added servers","",6.8,[(178.9,188),(182.8,188)],("aq worker-servers","SERVER 2 gate"),way=2,port=0,p=4),
 # model access: ai-api-unified in both places
 K("egress-gateway","Egress proxy","HTTP Gateway","MODEL TURNS",[(63,184.5),(50,186),(35,188.4)],(9,9),("Egress proxy","HTTP Gateway"),"model",n=3,r=.5),
 K("planner-gateway","Planner and Task Manager","HTTP Gateway","PLANNING AND WRITING CALLS",[(18,82.6),(24,90),(34,95),(34.4,130),(34,150),(30,161.4)],(7,8),("Planner","HTTP Gateway"),"model"),
 K("chat-gateway","Agent Chat","HTTP Gateway","SPEAKER TURNS",[(-54,78),(-44,89),(-26,91),(-12.6,93),(-13.4,116),(-13.4,138),(-8,152),(-4,168),(7.4,170)],(4,8),("Agent Chat tiers","HTTP Gateway"),"model"),
 K("worker-gateway","Run service","HTTP Gateway","RUN GRANTS",[(101,118),(100,121.3),(70,121.3),(54,122),(51,132),(51,156),(46,163),(34.6,164.6)],(6,8),("Run service link","HTTP Gateway"),"model"),
 K("router-providers","Router","Model providers","CLASSIFY",[(81.4,109),(66,110),(55,116),(52.6,134),(52.6,170),(50,200),(46,216)],(8,None),("Router",None),"model",split=[(-9,247),(20.6,247),(50.6,247)],split_z=(11,16.4,9.2)),
 *[K(f"gateway-providers-{i}","HTTP Gateway","Model providers","MODEL CALLS",[(x,190.6),(x,206),(X,247)],(13,Z),("HTTP Gateway",t),"model",r=.62) for i,(x,X,Z,t) in enumerate(((12,-6.6,14.2,"ANTHROPIC"),(21,23.4,19.8,"OPENAI"),(30,53.4,12.4,"GOOGLE")))],
 K("server-1-gateway","Added servers","HTTP Gateway","MODEL TURNS",[(181.6,152.8),(170,160),(162.2,172),(162,204),(150,216.5),(110,218.5),(70,215.5),(44,203),(34.4,191)],(5.6,10),("SERVER 1 gate","HTTP Gateway"),"model"),
 K("server-2-gateway","Added servers","HTTP Gateway","MODEL TURNS",[(181.6,191.6),(174,206),(164,218),(110,220.5),(70,217.5),(41,205),(31.5,191)],(5.6,10),("SERVER 2 gate","HTTP Gateway"),"model"),
 # the record: state and events
 K("planner-events","Planner and Task Manager","Event service and Postgres","STATE AND EVENTS",[(2,82.6),(4,94),(9,104.8)],(7,None),("Planner","Opening curb"),"events",down=True),
 K("tasks-events","Task service","Event service and Postgres","STATE AND EVENTS",[(60,72.6),(58,84),(42,97),(27.6,111.6)],(7,None),("Task service","Opening curb"),"events",down=True),
 K("scheduler-events","Scheduler","Event service and Postgres","STATE AND EVENTS",[(95,65.4),(93,78),(78,92),(48,101),(28.8,115.6)],(7,None),("Scheduler north","Opening curb"),"events",down=True),
 K("worker-events","Run service","Event service and Postgres","STATE AND EVENTS",[(99.4,101.4),(97.6,95),(76,96.4),(52,107),(29.2,119.6)],(6,None),("Run service link","Opening curb"),"events",down=True),
 K("chat-events","Agent Chat","Event service and Postgres","STATE AND EVENTS",[(-50.8,73.4),(-42,87.4),(-24,88.6),(-8,97),(4.8,111)],(4,None),("ENTHUSIAST","Opening curb"),"events",down=True),
 K("edge-events","Edge","Event service","LIVE EVENTS",[(-16.0,57.4),(-21,58.4),(-24.0,61.5),(-23.9,86),(-10,96),(5.6,108.6)],(12.8,None),("aq edge-planner","Opening curb"),"events",way=2),
 K("events-health","Event service","Muxxy Health","PROBLEMS",[(3.6,121.6),(.6,124.4),(-1.4,125.4)],(None,3.4),("Opening curb","Health plinth"),"events"),
 # an optional private note
 K("worker-chat","Run service","Agent Chat","PRIVATE NOTE",[(103.4,101.4),(103,92.6),(70,90.4),(40,88.8),(28,88.6),(0,88.4),(-30,90),(-44,86),(-49.4,79)],(4.6,4),("Run service link","ENTHUSIAST"),"work",r=.3),
]
def corridors(pad=1.3):
    """Strips of ground each connection needs, so no module stone stands in its way."""
    out = []
    for l in LINKS:
        w = pad+(l.get("n", 1)-1)*.6
        for P in ([l["pts"]]+[[l["pts"][-1], q] for q in l.get("split", ())]):
            for (x0,y0),(x1,y1) in zip(P, P[1:]):
                m = max(1, int(max(min(abs(x1-x0), abs(y1-y0))/3, 1)))
                for i in range(m): a, b = i/m, (i+1)/m; X, Y = sorted((x0+(x1-x0)*a, x0+(x1-x0)*b)), sorted((y0+(y1-y0)*a, y0+(y1-y0)*b)); out.append((X[0]-w, X[1]+w, Y[0]-w, Y[1]+w))
    return out
if __name__ == "__main__": print(len(LINKS), "links;", len(corridors()), "strips")
