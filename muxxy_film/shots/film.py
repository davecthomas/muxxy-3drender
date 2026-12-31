"""The film in one place: every scene's camera, guide pose, light and narration. The renders and the storyboard page both read this.
cam and look are metres (x east, y north, z up), before the warp that render.py applies to everything. swim(at, heading, lean): heading 0 is north, 90 is east.
Light is daylight that has come down through the surface, plus what the city itself gives off. Nothing is lit for the guide alone."""
def F(id, cam, look, lens, guide, note="", **k): return dict(id=id, cam=cam, look=look, lens=lens, guide=guide, note=note, **k)
def swim(at, heading, lean, t=.5, point=None): return dict(at=at, face=heading, lean=lean, mode="swim", t=t, point=point, arms=1)
def hover(at, point=None, arms=1, t=1.3): return dict(at=at, face=0, lean=0, mode="hover", t=t, point=point, arms=arms)

SCENES = [
 dict(n=21, title="The reef", place="A coral reef outside the city", move="Swim beside the guide along the reef. He stops, and the camera drifts closer until the ink covers it.",
  vo="", light="Sun through the surface, on bright coral. The city is a dark outline in the distance. The ink takes all of it away.",
  frames=[
   F("21A",(-94,-113.5,8.2),(-92,-100,9),27,hover((-92.5,-100.5,9.3),(-92,-113,9)),"Muxxy swims past coral with the camera beside him. He sees it, stops and turns, and a charge of light runs over his skin. Then he throws a cloud of ink at the lens and darts away. The ink covers everything, and the opening text comes up on that black.",stage=True)]),
 dict(n=1, title="The drowned city", place="Open water, south of the city", move="Start close on the laptop, move in on the guide, then pull back until all four agents are in frame. Chase the merged block into the city and drop to its channels and cables.",
  vo="You close your laptop, and the work keeps going. This is Muxxy, the open meta-harness for converting ideas to deployed code, at scale. A harness is the program that runs a coding agent. A meta-harness is the layer above it. It decides what work to do, gives each piece to the right model, and sees it through. Give Muxxy a goal, and it plans the work, writes the code, reviews it, fixes it, merges it, and watches CI finish. Each small stone here is a module of its code. The large buildings are its services. Light in the stone channels is work on the move. Amber cables carry calls to the models, and violet ones carry the record.",
  light="One sun, through one rippling surface. Its net of light moves over everything. The city is dark until the laptop closes, then its channels light.",
  frames=[
   F("01A",(-13.2,-71.4,6.0),(-8.6,-62,5.7),26,hover((-4.9,-58.6,6.6)),stage=1,flow=1,note="A laptop stands open on a plinth on the far shore, with the dark city behind it. Its light is on the guide. The lid closes, and the lines on its screen swim away and keep going."),
   F("01B",(-6.6,-75.6,8.6),(-6.6,-58,10.1),25,hover((-6.6,-64.4,7.5)),stage=1,go=1.9,note="The web address MUXXY.WEB.APP, and the tagline under it: THE OPEN META-HARNESS FOR CONVERTING IDEAS TO DEPLOYED CODE, AT SCALE. It rises behind the guide on one great stone, and each word lights as it is spoken. The guide lifts an idea in one arm, and it comes out of another as code. Then blocks of code rise from the whole sea floor, and the line holds."),
   F("01C",(-4.6,-76,10.8),(-4.4,-60,10.9),25,hover((-12.8,-58.4,15.3)),stage=1,go=1.5,note="A seahorse is a coding agent. The bronze harness closes round it and lights, and it starts to write."),
   F("01D",(-2,-81.5,14.2),(-2,-60,14.1),25,hover((-2,-59.4,16.9)),stage=1,go=1.6,note="Pull back. Now there are four agents in harness, and the guide sits above them on META-HARNESS with a rein to each. It picks tasks out of the water and sends each one down a rein."),
   F("01E",(-2,-80,14.2),(-2,-60,14.1),25,hover((-2,-58.6,18.3)),stage=1,go=1.6,note="One goal from start to finish. GOAL splits into four tasks, the agents write them, a light checks them, one red line is fixed, and the four become one block."),
   F("01F",(-117.8,181.7,8.1),(-118.2,199.9,6.0),24,hover((-125.6,196.4,9.0)),cut=1,late=.35,note="The merged block sweeps past the lens and into the city, where it lands beside the module stones. Their carved names light up outward from it. Each stone is a real Muxxy module, and its height follows its line count."),
   F("01G",(40,-12,44),(70,66,8),18,hover((37,6,38.5)),cut=1,wipe=1,late=-.6,note="A burst of bubbles, and we are over the city. The large buildings light one after another: Planner, Task service, Scheduler, Temporal and Run service."),
   F("01H",(23.8,56.4,20.4),(37.5,63.8,13.0),24,hover((36.4,72.0,14.6)),go=1.6,note="Down to an aqueduct. Blocks of work ride along it in the light."),
   F("01I",(12,88,15),(19.5,118,1),23,hover((15.5,108,12.0)),go=2.7,note="Behind the Planner. Amber beads run along the model cables, then violet beads run along the event cable.")]),
 dict(n=22, title="Talk with Muxxy", place="Open water, south of the city", move="Hold on the guide and the button, side by side. Drift a little for each new thing you can say.",
  vo="And you can run Muxxy by talking. Press Talk with Muxxy, on any page. This is speech to speech. You talk, and Muxxy talks back. Ask what needs you. Ask about any goal, plan or task. Say, make a new goal, and Muxxy fills in the form as you answer. Tell it to approve the plan, pause the work, or merge the change. Before a merge, it asks, and waits for a clear yes. Talk over Muxxy at any time, and it stops to listen.",
  light="The same sun as the shot before the city, a little lower. Your voice is amber and Muxxy's is violet.",
  frames=[
   F("22A",(-22,-74,9.6),(-10,-58,11.2),25,hover((-18.5,-61.1,11.1)),stage=1,note="The real Talk with Muxxy button hangs beside the guide, a person and a robot face to face. It is pressed, and a ring spreads from it. Page after page lifts away behind it, and the button stays: OVERVIEW, GOALS, REPOS, HEALTH."),
   F("22B",(-20.8,-73.2,10.0),(-10.2,-57.6,11.0),25,hover((-18.4,-60.4,11.0)),stage=1,go=1.6,note="SPEECH TO SPEECH. An amber wave runs from the button to the guide. A violet one runs back."),
   F("22C",(-19.2,-75.0,10.4),(-9.6,-58.4,11.4),25,hover((-17.4,-61.1,11.7)),stage=1,go=1.6,note="NEEDS YOU comes up with two things under it: APPROVE A PLAN and MERGE A CHANGE. Then GOAL, PLAN and TASK each write their answer as they are named."),
   F("22D",(-20.4,-74.2,11.0),(-9.8,-58.0,11.2),25,hover((-18.2,-61.3,11.4)),stage=1,go=1.6,note="A form titled NEW GOAL. Its lines fill in as words run up to it from the button."),
   F("22E",(-18.8,-75.4,10.6),(-9.4,-58.6,11.4),25,hover((-17.4,-61.3,11.9)),stage=1,go=1.6,note="PLAN gets a tick. WORK stops where it is. CHANGE comes forward, MERGE IT? hangs over it, and everything waits. YES goes up from the button, and it becomes MERGED."),
   F("22F",(-21.0,-73.4,10.0),(-10.4,-57.8,11.0),25,hover((-18.6,-60.6,11.0)),stage=1,go=1.6,note="Muxxy is talking, and the violet wave runs. An amber one cuts in. The violet bars drop, and the sign reads LISTENING.")]),
 dict(n=2, title="What you can hand it", place="The far shore, then above the task sandboxes", move="Drop to the sea floor and drift past the standing stones, then push in on the gate. Out of a burst of bubbles, look down on the task sandboxes.",
  vo="Start with whatever you have. An idea, in one sentence. A design document. Issues from your tracker. A pull request that somebody else wrote. Or a label, and Muxxy takes every issue that gets it, now and later. The Edge checks who you are and what your role allows. The work then runs in task sandboxes, and auto-scaling adds more as more people use Muxxy.",
  light="One wide shaft across the standing stones. Each glyph lights as it is named. The arch behind stays black until the guide enters it.",
  frames=[
   F("02A",(1.4,-70,7.4),(1.6,-36,9.0),18,hover((-1.0,-52,7.0),(-10,-41,8)),"AN IDEA, A DOCUMENT, ISSUES, A PULL REQUEST and A LABEL are standing stones in front of the gate. The guide points to each as it is named."),
   F("02B",(-1.5,-35,5.0),(0,-4,14.5),17,hover((6.6,-17,9.2),(3,-6,17)),"EDGE is carved over the arch, with SIGN-IN, ROLES and ROUTING. The CONSOLE and the MH command line stand on each side."),
   F("02C",(168,110,45),(158,164,-3),16,hover((156,126,33.7),(150,160,6)),"From above, the field of task sandboxes. Each task that comes in gets a sandbox of its own, and it lights. Then the added servers light, row after row.",cut=1,wipe=1,late=-.5)]),
 dict(n=3, title="Documents", place="The document hall, west of the Planner court", move="Turn left off the causeway and rise along the pages, then close in on the corrected one.",
  vo="Hand it a technical design, a spec or a PRD, and Muxxy reviews the document before anyone builds from it. It looks for anything that would make the work wrong, late or unsafe. Then it fixes what it found, in a pull request, and reviews the document again. Stop there, with a better document. Or keep going, and Muxxy plans it and builds it.",
  light="One shaft across both pages. The marked lines burn amber on the left and cyan on the right.",
  frames=[
   F("03A",(-17.5,40.4,6.8),(-36.6,51.2,9.0),18,hover((-29.8,42.6,8.2),(-39,47,10)),"An open book, taller than a house. The left page is REVIEW, with the lines it questions lit in amber. The right page is IMPROVE, with the same lines corrected in cyan."),
   F("03B",(-23.0,41.2,9.2),(-34.2,53.4,9.4),23,hover((-32.6,45.4,9.2),(-34.5,53,10.5),2),"Close on the corrected page. The guide runs an arm along a line, and it turns cyan.")]),
 dict(n=4, title="The plan", place="Planner court", move="Low push toward the wall, rise along the relief as light climbs the carved tree, then pan right to the approval arch.",
  vo="To build, a planning agent reads your repositories and breaks the goal into small tasks, in order, each sized for one pull request. Turn on plan review, and a second model hunts for mistakes in the plan before any code exists. You approve one plan. From there, Muxxy can take it all the way.",
  light="The shaft falls almost along the wall, so each branch throws a long shadow. Two narrow shafts pick out the stones by the arch.",
  frames=[
   F("04A",(-8.5,40.6,2.6),(1.5,60,16),17,hover((-9.4,51.4,8.4),(0,59,14)),"Extreme low angle. PLANNER is carved at the base. Above it a trunk of light divides into branches, and each branch ends in a task stone."),
   F("04B",(8.5,50,4.6),(33,50,8.4),23,hover((29.0,50,5.0),(32.3,51,14.7)),"REVIEW and PLAN are standing stones on each side of the arch, turned to face each other. The arch reads YOU APPROVE. The guide waits under the bar, and it lifts.")]),
 dict(n=20, title="One task, start to finish", place="High over the city", move="Start over the Planner, then rise and draw back until every building is in frame, and hold there while the task crosses the city.",
  vo="Follow one task the whole way. The Scheduler starts it. An agent writes the code in a sandbox, and gets its model through the gateway. The repo's own tests run. Another agent reviews the change. Then it merges into main, and CI passes.",
  light="The city is dim. The task is the brightest thing in it, and it lights each building as it arrives.",
  frames=[
   F("20A",(-14,4,50),(34,66,14),24,hover((-12.4,14.3,44.1),(0,59,20)),"High over the Planner court. A bead of light leaves the Planner and runs along the channel to the Task service."),
   F("20B",(-30,-64,150),(2,108,0),21,hover((-37.0,-53.2,137.8),(95,56,40)),"The whole city from the south. The task leaves a lit line behind it, and the name of each building comes up as it arrives. Amber light runs from the sandboxes to the gateway and on to the models. Violet light runs from each building to the Event service.",go=5.0,late=2.2,rest=.30,flow=.5)]),
 dict(n=5, title="The Scheduler", place="The east street", move="Fast tracking shot along the niches, then rise and look down the whole flight of gates before diving through them.",
  vo="Every task passes the same gates, in the same order. The kill switch, outside systems, the goal, its budget, the files it will change, and an available task sandbox. Tasks that touch different files run at the same time, so a big goal moves on many fronts at once.",
  light="Cyan from the filled niches on the left. One shaft falls down the flight of gates.",
  frames=[
   F("05A",(42,46.6,3.8),(62,56.6,8.8),19,swim((55.6,45.7,7.4),84,-60,.3,point=(58,55,9)),"The TASK SERVICE wall fills the left of the frame. Each niche holds a task stone, and some are lit."),
   F("05B",(42.5,48.6,20.5),(80,50,19.5),19,swim((57.5,45.2,18.4),84,-60,.6,point=(62.4,49.7,9.4)),"Down the flight of gates, each higher than the last, so every name can be read at once: KILL SWITCH, OUTSIDE SYSTEMS, GOAL, BUDGET, FILES, FREE SANDBOX.")]),
 dict(n=6, title="Temporal", place="The nautilus", move="Come out under the last gate, tilt up, then swim in close along the chambers.",
  vo="Long work has to survive a bad night. Temporal saves every step of every task. If a server restarts, finished steps are not run again, and the task goes on from the last one saved.",
  light="A single shaft from the south. The finished chambers are lit from inside, and the open one is dark.",
  frames=[
   F("06A",(105.2,38.0,4.0),(127.5,50,16.8),15,swim((111.8,45.9,8.2),64,-52,1.0,point=(121,52,17)),"A nautilus the size of a cathedral, cut open. ROUTE, RUN, PUBLISH and CHECKS are sealed and lit. REVIEW, FIX and MERGE are still to come, toward the mouth."),
   F("06B",(110.5,41.5,23),(127,50.5,24),21,hover((123.1,43.3,20.2),(126,48.5,26.5)),"Close on the chamber walls. Mother of pearl shows where the stone has worn away.")]),
 dict(n=7, title="The right model", place="The Run service, north of Temporal", move="Drop off the shell, sweep across the gears, then slide left to the router in the same building.",
  vo="Every piece of work gets the right model. The router judges how hard the task is. Then it picks a model, and the harness to run it in, as a pair. Easy work can go to a cheaper pair. Hard work gets a stronger one. If a run fails and another model could do better, the next pair takes over. After that comes the next tier up, when the task allows it. The judge has a backup too. If its provider goes down, a model from another provider does the judging, and the work keeps moving.",
  light="The shaft comes across the gears from the right. The router's own light catches its lower half.",
  frames=[
   F("07A",(121,74,6.5),(136,97,12.5),20,hover((142.0,86,10.0),(144,96,15)),"Brass gears in relief, gone green, with RUN SERVICE carved below. The guide hangs at the edge of the beam."),
   F("07B",(96.0,71.6,6.2),(90,98,10.5),20,hover((101.2,89.0,9.4),(95.6,97,10)),"The router is a room in the same building, marked AI-API-UNIFIED. One line of light divides into three, each through a brass wheel, to EASY, STANDARD and COMPLEX.")]),
 dict(n=8, title="The sandboxes", place="Across the chasm", move="Glide east along the front of the sandboxes. Swing out to the added servers, then drop to one sandbox.",
  vo="Here is where the code gets written. Each run has a sandbox of its own, and they work in parallel. When there is more work than room, Muxxy can add servers. No agent in here holds a provider key, or any way to push code.",
  light="Almost no daylight. Each working sandbox is lit from inside.",
  frames=[
   F("08A",(114,130.5,14.4),(114.5,148,7.0),14,hover((106.6,141.2,13.5),(115,141,5)),"The sandboxes from the front: rows of stone boxes filled with sand and sealed under glass, each with SANDBOX carved on the front. They light from inside as work reaches them."),
   F("08B",(139,130.5,14.6),(139,148,7.0),14,hover((133.0,141.0,13.5),(143,142,5)),"Further along the same row. Every sandbox in sight is lit and working."),
   F("08C",(160,127,17),(190,161,6.5),22,hover((163.9,139.2,14.6),(181,149,10.5)),"Across the water, SERVER 1 and SERVER 2 are carved over their own gates, with more sandboxes behind them."),
   F("08D",(152.0,133.6,13.0),(157.6,146.6,3.0),21,hover((168.6,146.4,7.4),(158.2,146.0,3.6),2),"Down to one sandbox, close enough to see through the glass. One agent works on the sand inside, sealed off from everything else. The guide waits outside.")]),
 dict(n=9, title="Egress proxy and gateway", place="West of the sandboxes", move="Follow the aqueduct back through the strait, then the amber cables up to the vault.",
  vo="Every connection in or out of a sandbox goes through the egress proxy, which allows only the hosts on its list. Model calls go on to the HTTP Gateway. It holds the keys, so no agent ever has to. It prices every turn as it happens, and checks what the run has spent before the next one starts.",
  light="Warm light leaks through the strait from the gateway side. The openings that are not on the list are walled up.",
  frames=[
   F("09A",(91.4,176,10.6),(72,174.6,12.0),20,hover((82.4,169.2,12.0),(72,174,8)),"EGRESS PROXY and ALLOWLIST are carved above one narrow strait. The worker's aqueduct comes in through it, and the amber cables leave from its west side."),
   F("09B",(55.5,170.5,4.2),(36.5,176.6,11.5),19,hover((42.4,165.2,9.4),(37,173,15)),"The vault door, with a brass key in relief. HTTP GATEWAY is carved below it. Amber cables climb into it from both sides.")]),
 dict(n=10, title="Any model", place="The foundation under the gateway, then the edge of the city", move="Sink to the foot of the gateway and slide along its foundation stone. Then rise and follow the cables out over the edge.",
  vo="Now look at the stone under the gateway. The same stone lies under the router. This is AI API Unified, an open source library, and every model call Muxxy makes goes through it. It puts models from many makers behind one interface. Anthropic. OpenAI. Google. And more. So your work is never tied to one of them. When a better model comes out, you change a setting. Your plans, your reviews and your label watches carry on as they were. And you can bring your own keys. The best model will change, again and again. What you build here is ready for the next one.",
  light="Amber from the seam that runs round the foundation, and one shaft down the front of the vault. The providers stand in the dark until their names are said.",
  frames=[
   F("10A",(55.4,171.0,3.6),(38,177.6,5.4),16,hover((44.8,167.0,8.0),(38.9,176,1.9)),"AI-API-UNIFIED is carved in the pale foundation under the HTTP GATEWAY, with an amber seam above it. The cables from the sandboxes climb over it into the vault."),
   F("10B",(40,200,36),(22,246,24),18,hover((24.4,208.4,31.6),(22,245,25)),"Past the edge of the city, where the sea floor drops away. Amber cables run out to the dark towers of ANTHROPIC, OPENAI and GOOGLE. The guide points to each as it is named.")]),
 dict(n=11, title="The pull request", place="The bridge to the code host", move="Turn west and follow the pull request block across the bridge.",
  vo="The Run service opens the pull request, and the repository's own checks run. If one fails, a fix run starts from the failed job's own log.",
  light="The shaft comes from the south side of the road, so the block casts a shadow longer than itself.",
  frames=[
   F("11A",(1.5,148.6,5.0),(-25,150.2,11.4),22,hover((-10.0,153.8,8.2),(-24,151,7)),"One bridge over the chasm, and one aqueduct beside it. The CODE HOST arch is on the far side, with GITHUB below the name. The pull request block passes under it.",pr=(-30.5,150,5.4)),
   F("11B",(-27.5,146.6,4.6),(-43,151,11.6),19,hover((-35.5,154.6,8.4),(-39,151,6)),"The CHECKS arch, with THE REPO'S OWN CI below the name. The PULL REQUEST block stops under it while the check marks light.",pr=(-38,150,5.6))]),
 dict(n=12, title="Review and fix", place="The Review gate", move="Continue through the Checks arch and stop. Hold on the gate, then swing left to the second block.",
  vo="Then a different model reviews the change, with one question. Would it make main worse? If it would, Muxxy fixes it and reviews it again. Smaller findings never hold it up. They become issues for a later goal. Muxxy does the same for a pull request that a person wrote. It can review it, comment on it, fix it, and merge it. You choose where it stops.",
  light="One shaft down the front of the gate. Half of it stays black.",
  frames=[
   F("12A",(-47.5,152.4,5),(-70,149.8,11.4),19,hover((-59.5,155.0,7.8),(-67,151,7.5)),"The REVIEW gate asks DOES IT MAKE MAIN WORSE? Scales are in relief on the left pier, above FIX RUN. Main is visible through the gate.",pr=(-65,151.6,6.4)),
   F("12B",(-46.2,151.2,7.4),(-59.6,146.6,5.8),23,hover((-58.2,152.6,5.6),(-58,147,6),2),"A second block waits at the gate, marked PULL REQUEST, BY A PERSON. The guide turns it over, and a cracked corner closes.",pr=(-66,151.6,6.4))]),
 dict(n=13, title="Main", place="The wall at the west end", move="Slow push toward the wall, then rise with the block to the gap it fills.",
  vo="After a clean review, the change can merge. The task is done when the repository's own CI passes on the merge. Main gets better one pull request at a time, day and night.",
  light="The widest shaft in the film. When the block seats, the CI lantern above lights the whole wall.",
  frames=[
   F("13A",(-86,146,6.5),(-128,151,17),21,hover((-101,155.5,14.0),(-119,152,24)),"A stepped wall of blocks, carved with the names of real merged pull requests. The oldest courses are crusted with barnacles, and the newest are clean. The new block moves toward the last gap.",pr=(-112,144.6,18.5)),
   F("13B",(-108,133,28),(-140,151,35.5),19,hover((-120.5,157.5,29),(-132,153.4,25.5),2),"Level with the gap as the block slides in. CI is carved on the tower above, with its lantern burning.",pr=(-126.5,153.2,24.7))]),
 dict(n=15, title="The Task Manager", place="The lighthouse on the Planner", move="Fly back over the roofs as the beam comes round, then follow it down to the stopped channel.",
  vo="Some tasks stop. About once a minute, the Task Manager checks every open task and takes the next step. It resolves the conflict, reruns the check, or tries a stronger model. When the decision is yours, you get the button that makes it. Or press Talk with Muxxy, and say what you want done.",
  light="The lighthouse is the key light. Its beam crosses the roofs once a turn.",
  frames=[
   F("15A",(1,40,47),(29,76,47.6),23,hover((9.6,60,50.5),(28,73,58)),"TASK MANAGER is carved on a lighthouse built into the Planner's own block, because both run as one process. Its beam goes out over the roofs.",beam=62),
   F("15B",(41,88,44),(66,61,28.5),24,hover((44.7,75.1,39.0),(64,66,30.6)),"Over the Task service roof. One of the channels to the Scheduler has turned red, and the beam has found it. The guide points it out.",beam=106,drop=-26)]),
 dict(n=16, title="The label watch", place="On the wall of the private network, facing the trackers", move="Swing out over the chasm and turn back to face the eye as it opens. Then track the issues in from below.",
  vo="Some goals never have to end. Give Muxxy a label to watch. Every five minutes it looks for new issues that carry it. It plans each one, builds it, and sends it through the same review. Set a budget for each month and leave it on. Month after month, the system it looks after keeps getting better.",
  light="One shaft on the eye. The pupil is the only cyan light in the frame until the issues reach it.",
  frames=[
   F("16A",(-29.5,-4.0,17.5),(-34,31,17.4),18,hover((-25.0,12.5,13.5),(-33,28,23)),"A great stone eye on the wall, turned to the TRACKER tower across the chasm. LABEL WATCH and EVERY FIVE MINUTES are carved below it. It has a tick for each look in an hour."),
   F("16B",(-24.0,9.5,6.0),(-33.5,23,21.5),16,hover((-33.3,9.6,15.5),(-31,14,28),1),"From deep in the chasm, looking up. Issue stones cross the water in a line, one after another, and the eye takes them in.")]),
 dict(n=17, title="The record", place="Down through the square, then the hall", move="Tip over the edge of the round opening and sink through it. Level out above the pool, then spiral back up the column.",
  vo="Nothing is lost down here. Postgres holds the state of every goal, plan and task. The Event service records each decision, in order, whoever made it. You can always see what Muxxy did, and why.",
  light="A single shaft falls through the opening. Violet comes from the thread of events.",
  frames=[
   F("17A",(28,94,25),(16.5,117,-4),20,swim((21.2,100.8,15),90,-105,.5,point=(16.5,116,8)),"Looking down into the opening. The carved column goes down through its center. The guide dives past."),
   F("17B",(16,79.5,-22.8),(16,118,-15.0),21,hover((9.2,92.6,-14.6),(16.6,109.5,-20.6)),"Just above a pool of still brine, on the center line. POSTGRES is on the base of the column. The services that keep their state here stand on their own shafts."),
   F("17C",(12.6,103.2,8.4),(16.6,118,14.4),20,hover((21.2,110.2,11.2),(18.2,114.2,14.4)),lit=.28,note="Close on the column. The record winds upward in raised letters, with a violet thread under them. The guide follows a line with one arm.")]),
 dict(n=18, title="It heals itself", place="The statue in the square", move="Rise out of the opening and find the statue. Climb it slowly as the seams close, until the guide is face to face with itself.",
  vo="Muxxy looks after itself the same way. Muxxy Health reads the problems its own services log, and works out which ones are defects. It can file each one as an issue, and a standing goal plans the fix, builds it and ships it. A day after the fix deploys, Muxxy checks that it worked. If the problem comes back, the issue opens again. This system finds its own faults and repairs them.",
  light="Red light from the open cracks below, gold and cyan from the closed ones above. One shaft on the face.",
  frames=[
   F("18A",(-2.6,105.5,6.0),(-5.2,126.5,11.2),16,hover((-11.4,115.6,8.6),(-6,122,10)),"A statue of Muxxy, cracked through by time. The lower cracks burn red. The upper ones have closed in gold and light. MUXXY HEALTH is carved on the base, with FOUND, FILED, FIXED, CHECKED."),
   F("18B",(-1.2,108.6,19.0),(-5.2,126.0,17.6),24,hover((-0.6,118.8,15.4),(-4,124.5,16.5),2),"Close on the face. The guide lays an arm on the last open crack, and it fills with light.")]),
 dict(n=19, title="Built with itself", place="High above, then the top of the column", move="Rise fast until the whole city is in frame with every channel and cable lit, then come down to the guide and hold.",
  vo="Muxxy is built with Muxxy. In seven weeks, it wrote more than five hundred of the pull requests merged into its own code. Give it a goal tonight, and see what is waiting in the morning. Ask for an account today, and get started bringing your ideas to fruition faster, with Muxxy.",
  light="The daylight fades until the channels, the cables, the sandboxes and the lighthouse are the only light left. Then the first light of morning.",
  frames=[
   F("19A",(15,12,68),(16,118,32),22,hover((8.0,26.5,64.0),(16,118,40)),"High above the whole city, with every channel and cable lit. It is alive.",flow=3,beam=200),
   F("19B",(16,91,50.0),(16,118,52.0),30,hover((16,114.6,54.4)),"Front view of the guide in the pose from the logo, above the Muxxy wordmark, with the city behind. The last stone reads ASK FOR AN ACCOUNT TODAY, with MUXXY.WEB.APP under it. Ideas swim in on the left and leave on the right as deployed code.",mark=(16,111.4,50.1,9.5),flow=2,rest=.10,sky=.35,sun=(222,34),pool=9,lit=1.7)]),
]
# waypoints between storyboard frames, where a straight line would run through stone: (camera, what it looks at)
VIA = {"01H":[((33,20,37),(44,66,12)),((25,43,28),(38,64,13))],"01I":[((19,58,45),(22,100,8)),((9,78,46),(20,110,4))],"05B":[((46,48.4,12),(72,52,14))],"07B":[((112,83,20),(97,97,12))],"09B":[((79,174.4,11.4),(55,174,9.5)),((60.5,174.2,12.2),(38,176,10)),((54.2,175.6,11.2),(37,176,9))],"10B":[((55,183,15),(30,205,22))],"15B":[((6,64,54),(34,66,40)),((20,92,50),(58,64,30))],
       "17B":[((22,110.5,8),(17,117,-14)),((21.5,109.5,-9),(16,112,-21)),((18,94,-17),(16,112,-20))],"17C":[((18.5,96,-17),(16,114,-6)),((21.4,110.4,-7),(16.4,117,4)),((20,108.4,6),(16.6,117,12))],"18B":[((-1,106,13),(-5.2,126,16))]}
# What the guide points at, and the words that introduce it. The same words light that stone. (first words said, place, what it is)
# seconds the camera takes to reach a frame, when it should hold the frame before it for longer
GO = {"02B":2.2,"02C":1.7,"03B":1.5,"04B":2.0,"05B":1.9,"06B":1.7,"07B":1.6,"08B":4.2,"08C":1.5,"08D":1.25,"09B":2.2,"10B":2.6,"11B":1.5,"12B":1.6,"13B":1.8,"14B":1.6,"15B":2.0,"16B":1.25,"17B":2.2,"17C":1.55,"18B":2.0,"19B":2.6}
for _s in SCENES:
    for _f in _s["frames"]:
        if _f["id"] in GO: _f.setdefault("go", GO[_f["id"]])
from muxxy_film.shots import story
for _s in SCENES:
    _s["light"] = story.LIGHT.get(_s["n"], _s["light"])
    for _f in _s["frames"]: _f["note"] = story.NOTE.get(_f["id"], _f["note"])
POINTS = {
 1: [("the layer above",(-2,-7,20),"EDGE"),("plans the work",(0,59,14),"PLANNER"),("writes the code",(110,150,8),"the sandboxes"),("reviews it",(-69,150,17),"REVIEW"),("merges it",(-120,150,10),"MAIN"),("watches CI finish",(-145,150,37),"CI"),("Each small stone",(-39,72,7),"a module stone"),("The large buildings",(0,59,12),"PLANNER"),("Light in the",(-14.5,46,14),"an aqueduct")],
 2: [("An idea",(-17.5,-44.5,6),"AN IDEA"),("A design document",(-10,-40.5,6),"A DOCUMENT"),("Issues from",(8.2,-39.5,6),"ISSUES"),("A pull request",(14.8,-42,6),"A PULL REQUEST"),("Or a label",(21,-46,6),"A LABEL"),("The Edge",(0,-7,19),"EDGE"),("in task sandboxes",(125,160,6),"the task sandboxes"),("adds more",(200,166,6),"the added servers")],
 3: [("a technical design",(-39,48,10),"REVIEW page"),("it fixes",(-34.5,53,10.5),"IMPROVE page")],
 4: [("a planning agent",(0,59,6),"PLANNER"),("small tasks",(2,59,21),"the task stones"),("a second model",(26,56,6),"REVIEW stone"),("You approve",(32.3,50,14.7),"YOU APPROVE")],
 20: [("one task",(0,59,20),"PLANNER"),("The Scheduler",(94,50,36),"SCHEDULER"),("a sandbox",(110,168,6),"SANDBOXES"),("the gateway",(26,176,16),"GATEWAY"),("own tests",(-41,150,18),"CHECKS"),("Another agent",(-69,150,18),"REVIEW"),("merges into main",(-119,150,12),"MAIN"),("CI passes",(-145,150,37),"CI")],
 5: [("Every task",(60,55,9),"TASK SERVICE"),("The kill switch",(62.4,49.7,9.35),"KILL SWITCH"),("outside systems",(68.4,49.7,13.55),"OUTSIDE SYSTEMS"),("the goal",(74.4,49.7,18.15),"GOAL"),("its budget",(80.4,49.7,23.15),"BUDGET"),("the files",(86.4,49.7,28.65),"FILES"),("an available task",(92.4,49.7,34.55),"AVAILABLE TASK SANDBOX")],
 6: [("Temporal saves",(121,52,18),"TEMPORAL"),("a server restarts",(126,48.5,26.5),"a chamber")],
 7: [("The router",(89.5,97,19),"ROUTER"),("Easy work",(83.4,97,7),"EASY"),("Hard work",(95.6,97,7),"COMPLEX"),("the next pair",(89.5,97,7),"STANDARD"),("The judge",(89.5,97,14),"the fork")],
 8: [("a sandbox of",(114.5,141,9.6),"a sandbox"),("add servers",(181,149,10.5),"the added servers"),("No agent",(158.2,146.4,3.0),"AGENT")],
 9: [("the egress proxy",(72.9,174.2,18.5),"EGRESS PROXY"),("the HTTP Gateway",(37.2,175,6.6),"HTTP GATEWAY"),("the keys",(36.8,176,16),"the key")],
 10: [("the stone under",(38.9,176,2.4),"AI-API-UNIFIED"),("AI API Unified",(38.9,178,2.4),"AI-API-UNIFIED"),("Anthropic",(-8,245,19.5),"ANTHROPIC"),("OpenAI",(22,245,25),"OPENAI"),("Google",(52,245,17.5),"GOOGLE")],
 11: [("the pull request",(-24,151,7),"PULL REQUEST"),("own checks",(-41,150,16),"CHECKS")],
 12: [("a different model",(-69,150,17.9),"REVIEW"),("one question",(-69,150,16.6),"the question"),("a person wrote",(-58,147,6),"PULL REQUEST, BY A PERSON")],
 13: [("can merge",(-119,151,12),"MAIN"),("CI passes",(-145,150,37.4),"CI")],
 15: [("the Task Manager",(28,73,56),"TASK MANAGER"),("the next step",(66,63.2,28.8),"the stopped channel")],
 16: [("a label to",(-33.5,28.4,23.6),"LABEL WATCH"),("Every five minutes",(-33,28,15),"EVERY FIVE MINUTES"),("plans each one",(-33,14,29),"an issue")],
 17: [("Postgres",(16.6,109.5,-20.6),"POSTGRES"),("The Event service",(18.2,114.2,14.4),"the record")],
 18: [("Muxxy Health",(-7,120,4),"MUXXY HEALTH"),("the problems",(-6,122,9),"an open crack"),("it worked",(-4,124.5,16.5),"the last crack")],
 19: [("built with Muxxy",(16,96,10),"the city")],
}
# Daylight: name, the spot it falls on, where it comes from (compass degrees), degrees off vertical, radius in metres, strength
SHAFTS = [
 ("Standing stones",(1,-43,4),186,24,29,1.15),("Document hall",(-36,51.5,8),128,24,10.5,1.0),("Watch",(-34,30,17),172,26,15,1.1),("Statue",(-5,126,14),140,20,8.5,1.0),
 ("Edge",(-3,-7,15),158,24,15,.95),("Tracker",(-34,-22,11),150,24,8.5,.6),("Causeway",(1,18,2),170,16,6,.5),
 ("Planner",(-1,58,15),206,25,14,1.0),("Plan stone",(26,43.4,5),262,26,4.6,.85),("Review stone",(26,56.6,5),252,24,4.6,.85),("Approve",(32.6,50.5,13),266,28,5.5,.8),
 ("Task wall",(58,55,11),196,24,8.5,.6),("Gates",(66,49.5,13),262,33,8,.95),("Middle gates",(78,49.5,20),262,30,7,.9),("High gates",(89,49.5,29),258,30,8,.9),
 ("Temporal",(124,46,22),206,30,19,1.0),("Run",(133,96.4,14),168,22,12.5,1.0),("Router",(90,96.5,12),196,22,11,.9),
 ("Sandboxes",(104,162,3),150,16,17,.5),("More sandboxes",(140,166,3),165,14,18,.45),("Added servers",(198,168,3),160,14,15,.45),("Egress",(73,175,16),96,25,11,.85),("Gateway",(37,174,12),92,27,10,.85),("Library",(38.8,177,2.2),98,30,10.5,1.0),("Router library",(89.5,95,2.2),190,28,8.5,.8),("Providers",(24,244,24),170,18,30,.8),("Provider west",(-10,244,20),160,20,14,.55),("Provider east",(52,244,17),175,20,13,.6),
 ("Code host",(-22,149,14),112,28,9,.85),("Bridge",(-14,150,2),140,20,6,.45),("Checks",(-41,149,13),108,28,9,.9),("Review",(-69,147,14),110,28,10,.95),("Second block",(-58.6,146.4,5.4),160,40,5,1.7),("Main",(-126,150,18),112,30,23,1.05),("Main sign",(-119,150,3),100,38,9,.8),
 ("Chat",(-67.5,66.5,2),190,12,6.5,1.25),("Enthusiast",(-48.1,76.6,10),188,30,8.5,1.35),("Historian",(-59.6,86.9,10),188,30,8.5,1.35),("Skeptic",(-76.4,86.9,10),188,30,8.5,1.35),("Minimalist",(-87.9,76.6,10),188,30,8.5,1.35),
 ("Lighthouse",(27,70,47),204,26,8.5,.8),("Hall",(16,111.5,-21),180,8,6.5,1.5),("Column",(15,113.6,20),200,18,8,.8),("Square",(24,108,1),180,22,10,.6),("Crown",(16,114,52),196,20,7,.8),
 ("West quarter",(-48,62,6),200,22,15,.6),("Roofs",(58,64,29),200,24,10,.5),("South roofs",(58,34,8),190,20,14,.45),
]
CLEAR = [((1.4,-70,7.4),(x,y,z)) for x,y in ((-17.5,-44.5),(-10,-40.5),(8.2,-39.5),(14.8,-42),(21,-46)) for z in (3,7)]+[((-86,146,6.5),(-120,y,z)) for y in (142,150,158) for z in (4,14)]+[((55.4,171.0,3.6),(38.9,y,z)) for y in range(163,190,3) for z in (.8,3)]+[((95.5,75,5.6),(x,95.2,1.7)) for x in range(80,100,4)]      # what else a camera needs to see
OPENING = dict(n=0, title="Too much to track", frames=[dict(id="00A", lens=35, note="A black screen. Panels of agent work light around the words as they are spoken, then the camera draws back until all of it is inside one laptop screen, in the same place as the laptop in the first shot under water.")])          # section 0 has its own small scene: muxxy_film/shots/opening.py
if __name__ == "__main__":
    import json, sys; json.dump(SCENES, sys.stdout)
