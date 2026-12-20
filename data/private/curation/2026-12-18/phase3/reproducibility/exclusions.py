# Curator decisions based on candidate-stem/answer inspection, not a claim of source re-verification.
E={}
def drop(c,number,reason):
 for t in number.split():
  y,n=t.split(':');E[f'Q408-{y}-{c}-{n}']=reason
drop('DSA','2009:009 2011:011 2018:011 2021:011','Heap adjustment coverage already retained elsewhere; reduce procedural redundancy.')
drop('DSA','2010:005 2011:004 2016:005 2022:004','Tree counting/height coverage replaced by derived full-k-ary-tree tasks and retained alternatives.')
drop('DSA','2010:009','Binary-search comparison-count template; retain 2023 alternative.')
drop('DSA','2010:010','Recursive call count may depend on implementation/base-case convention; avoid ambiguity.')
drop('DSA','2011:009','Hash lookup factors already covered in 2022 question 009 and other hash tasks.')
drop('DSA','2011:010 2012:001','Low-information routine recall/calculation; retain broader sorting and complexity tasks.')
drop('DSA','2012:006','Diagonal-zero assumption/self-loop condition not explicitly established in source stem.')
drop('DSA','2013:011','Radix-sort pass task already represented by 2021 counterpart.')
drop('DSA','2019:001','Older imported time-complexity task; redundant with diverse verified code-complexity items.')
drop('DSA','2024:001','Linked-list insertion/deletion coverage represented elsewhere; legacy source not locally reverified.')
drop('DSA','2018:004','Full-binary-tree counting largely subsumed by full-k-ary derivation tasks.')
drop('COA','2010:020 2012:020','Older bus terminology/specification may be dated; retain more general bus principles.')
drop('COA','2010:018','Register visibility concept duplicated by 2021 question 017 and related questions.')
drop('COA','2015:020 2022:044b','Disk access-time template represented by 2013 question 021; reduce redundancy.')
drop('COA','2011:014','CD-ROM random access wording is technically ambiguous; exclude pending clarification.')
drop('COA','2011:015 2010:015 2016:016','Memory-chip sizing/address coverage retained in 2009 and newer items.')
drop('COA','2014:013 2018:013 2023:013','Routine two’s-complement arithmetic/representation duplicated by retained alternatives.')
drop('COA','2016:012','Compiler recognition covered by richer 2022 question 020; retain 2015 direct-execution item.')
drop('COA','2017:012 2022:012 2013:012','Routine CPI/execution-rate calculations; other performance scenarios retained.')
drop('COA','2021:012','Historical numerical ranking conversion, less central than other architecture questions.')
drop('COA','2014:019','Bus-bandwidth template retained in 2024; other bus transfer tasks preserved.')
drop('OS','2011:030','Logical address formation depends on terminology and linking/loading model; avoid ambiguity.')
drop('OS','2013:029 2010:032 2010:031','Low-information OS boot/input/directory recall; richer related tasks retained.')
drop('OS','2014:025 2012:023 2015:024','User/kernel-mode questions overlap retained 2013 and 2021 tasks.')
drop('OS','2014:023','Scheduling-starvation template overlaps 2011 question 023 and 2016 design item.')
drop('OS','2015:023','Architecture-dependent interrupt register-saving assumptions; richer interrupt tasks retained.')
drop('OS','2012:025','Virtual-memory noncontiguous allocation wording may be overgeneralized.')
drop('OS','2010:028','Best-fit allocation overlaps Phase 1 pilot 2017 question 025.')
drop('OS','2014:027','Bitmap size calculation covered by 2023 question 025.')
drop('OS','2021:046a 2021:046b 2021:046c','Legacy boot/physical formatting assumptions; remove same-parent group to prioritize practical OS tasks.')
drop('CN','2010:036','Obsolete ICMP Source Quench; exclude from contemporary dataset.')
drop('CN','2013:040','SMTP seven-bit limitation ignores protocol extensions; historical ambiguity.')
drop('CN','2015:040','Cookie does not establish that this browser previously visited the host; ambiguous options.')
drop('CN','2013:034','Manchester polarity convention and waveform translation require independent resolution.')
drop('CN','2016:040','Maximum iterative DNS query count depends on delegation/cache assumptions; source reasoning ambiguous.')
drop('CN','2010:040','Recursive DNS count depends on interpretation; richer DNS scenarios retained.')
drop('CN','2014:040','Absolute claim about protocol use while browsing is context-dependent.')
drop('CN','2009:039 2014:038 2017:039','TCP slow-start/timeout template overlap and legacy initial-window assumptions; retain richer alternatives.')
drop('CN','2009:038','TCP acknowledgment sequence task represented by 2011 and 2013 variants.')
drop('CN','2009:040','FTP command/control connection knowledge covered by richer 2023 composite.')
drop('CN','2012:040','Email protocol identification overlaps other retained mail questions.')
drop('CN','2012:035','Basic Ethernet MAC service recall repeated in other link-layer material.')
drop('CN','2022:047b','Collision-distance template overlaps 2016 question 036; imported solution has prior arithmetic discrepancy.')
drop('CN','2022:034','Nyquist modulation template overlaps Phase 1 pilot 2009 question 034.')
drop('CN','2010:038','Broadcast storm mitigation depends on bridge/switch features; avoid overly broad device claim.')
# Preserve source-verifiable 2009–2017 coverage and reserve capacity for historical exposure in future Train.
def restore(c,number):
 for t in number.split():
  y,n=t.split(':');E.pop(f'Q408-{y}-{c}-{n}')
restore('DSA','2009:009 2011:004 2011:009 2013:011 2016:005')
drop('DSA','2018:008 2021:010 2023:004 2020:002 2021:005','Prefer fully source-traceable recent extraction; same skill family retained, including higher-order alternatives.')
restore('COA','2010:018 2016:016 2014:013 2016:012 2017:012 2014:019')
drop('COA','2021:017 2021:015 2022:013 2022:020 2023:012 2020:013','Prefer directly traceable source questions while retaining representative computational or conceptual coverage.')
restore('OS','2010:032 2014:025 2014:023 2010:028 2014:027')
drop('OS','2023:025 2021:023 2021:025 2019:014 2022:023','Prefer directly traceable alternatives and reduce historical model-exposure burden.')
restore('CN','2009:038 2012:035 2012:040 2014:038')
drop('CN','2021:040 2021:033 2018:033 2022:038','Prefer directly traceable alternatives and preserve topic coverage; reduce historical exposure.')
# Prior owner/audit holds take precedence over initial selection.
E['Q408-2021-COA-014']='Prior source-based Hold: IEEE 754 format is not explicitly restricted to binary; no silent assumption.'
E['Q408-2021-CN-034']='Prior source-based Hold: missing initial differential-Manchester signal convention.'
del E['Q408-2013-COA-012']
del E['Q408-2009-CN-040']
