#!/usr/bin/env python3
# Builds companies dataset: Green/Yellow/Red classification for German employers
import csv, json, re, unicodedata, datetime, os
import fetch_jobs

BASE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(BASE, "source-companies.csv")
OUT_DIR = BASE

def norm(s):
    s = unicodedata.normalize("NFKD", s.lower())
    s = re.sub(r"[^a-z0-9&\. ]+", " ", s)
    return re.sub(r"\s+", " ", s).strip()

# (pattern, tier, note, ticker, price_eur, trend)  first match wins
C = [
# ---- Known RED (troubled / crashed / insolvency risk / auto suppliers in crisis) ----
("teamviewer","R","Stock ~€5.80, down ~87% from post-IPO high; shrinking valuation, user-reported toxic culture","TMV.DE",5.80,"down"),
("apaleo","R","Early-stage hotel-tech startup, no public growth/financial data — relocation risk","",None,""),
("hellofresh","R","€3.62, near 52-week low, -39% YTD; shrinking customer base, strategy overhaul","HFG.DE",3.62,"down"),
("zf friedrichshafen","R","Up to 14,000 job cuts planned in Germany; heavy debt, EV division retreat","",None,""),
("continental","R","7,150 job cuts (majority Germany); company split, auto crisis","CON.DE",None,"down"),
("elektrobit","R","Continental subsidiary — parent in deep restructuring","",None,""),
("hella","R","Forvia group under heavy debt & restructuring","",None,""),
("faurecia","R","Forvia group — debt-laden, cost cutting","",None,""),
("benteler","R","Auto supplier in structurally declining segment","",None,""),
("brose","R","Auto supplier — announced multiple rounds of job cuts","",None,""),
("mann hummel","R","Auto supplier exposure, restructuring pressure","",None,""),
("kongsberg automotive","R","Auto supplier — margin pressure, restructurings","",None,""),
("borgwarner","R","Combustion-exposed auto supplier cutting capacity in Europe","",None,""),
("valeo","R","French auto supplier — repeated European job cuts","",None,""),
("mbition","R","Mercedes software unit — reorganized/absorbed, unstable setup","",None,""),
("krauss","R","Chinese-owned machinery maker, insolvency of parent units 2024","",None,""),
("mynaric","R","Insolvency proceedings 2025; laser-comms pioneer that ran out of cash","",None,"down"),
("evotec","R","Stock collapsed >80% from highs; CEO exit, restructuring","EVT.DE",None,"down"),
("morphosys","R","Acquired by Novartis, German site being wound down","",None,""),
("marley spoon","R","Penny-stock territory, ongoing losses","",None,"down"),
("mister spex","R","Stock down >80% since IPO, store closures","MRX.DE",None,"down"),
("spark networks","R","Went through insolvency/restructuring","",None,"down"),
("tier mobility","R","Massive down-round, merged with Dott, repeated layoffs","",None,""),
("grover","R","Down-round, debt restructuring, layoffs","",None,""),
("sellerx","R","Amazon-aggregator model collapsed, debt restructuring","",None,""),
("berlin brands group","R","Aggregator under debt restructuring","",None,""),
("movinga","R","Filed for insolvency","",None,""),
("fraugster","R","Insolvent (2022)","",None,""),
("careerfoundry","R","Filed for insolvency 2024","",None,""),
("elinvar","R","Wound down operations","",None,""),
("luko","R","French insurtech collapsed, sold in insolvency","",None,""),
("friendsurance","R","Long-struggling insurtech","",None,""),
("solaris","R","BaFin restrictions, heavy losses, emergency funding rounds","",None,""),
("banxware","R","Small fintech, unclear runway","",None,""),
("rocket internet","R","Delisted shell of former self","",None,""),
("bigpoint","R","Studio effectively shut down 2025","",None,""),
("goodgame","R","Repeated studio layoffs","",None,""),
("black forest games","R","Embracer-owned, hit by group-wide cuts","",None,""),
("fishlabs","R","Embracer-owned studio, cuts/closure risk","",None,""),
("crytek","R","Layoffs, canceled projects","",None,""),
("yager","R","Layoffs 2024, canceled live-service game","",None,""),
("wooga","R","Playtika winding down Berlin studio games","",None,""),
("intel deutschland","Y","Stock recovered spectacularly ($97, +320% 1yr; foundry deals) — but Magdeburg fab cancelled, DE presence small","INTC.US",None,"up"),
("ams ag","R","ams-OSRAM: heavy debt, restructuring","",None,"down"),
("dxc","R","Structurally declining IT outsourcer","DXC.US",None,"down"),
("credit suisse","R","Absorbed by UBS; German ops largely cut","",None,""),
("avocargo","R","Insolvent (2023)","",None,""),
("unu gmbh","R","E-moped maker went through insolvency","",None,""),
("caroobi","R","Effectively defunct","",None,""),
("homeday","R","Real-estate downturn casualty, layoffs","",None,""),
("rebelle","R","Resale platform — parent insolvency issues","",None,""),
("getsurance","R","Insolvent insurtech","",None,""),
("voltstorage","R","Funding struggles in home-storage price war","",None,""),
("baywa","R","Parent BayWa in severe financial crisis","",None,""),
("puma","Y","Recovered to €29.30 (+31% 1yr) after the 2025 crash; Anta takeover speculation","PUM.DE",None,"up"),
("wunder mobility","R","Pivoted repeatedly, shrunk","",None,""),
("aroundhome","R","Repeated layoffs","",None,""),
("adviqo","R","Declining esoteric-advice platform","",None,""),
("homify","R","Shrunk substantially","",None,""),
("dance ","R","E-bike subscription — cash-burn model in tough market","",None,""),
# ---- Known YELLOW ----
("mercedes","Y","Profitable but auto sector structurally declining in DE; China sales weak","MBG.DE",None,"flat"),
("bmw","Y","Solid balance sheet, but auto headwinds","BMW.DE",None,"flat"),
("daimler truck","Y","Decent demand, cyclical; Germany cost cuts","DTG.DE",None,"flat"),
("traton","Y","VW truck arm — okay but cyclical","8TRA.DE",None,"flat"),
("moia","Y","VW subsidiary — parent cutting up to 100k jobs group-wide","",None,""),
("robert bosch","Y","Giant & diversified, but cutting 13,000+ mobility jobs (~€2.5bn cost gap)","",None,""),
("bosch","Y","Giant & diversified, but cutting 13,000+ mobility jobs","",None,""),
("tesla","Y","Grünheide running, but EU sales down sharply, brand damage","TSLA.US",None,"down"),
("magna","Y","Large diversified supplier — safer than pure DE suppliers, still auto","",None,""),
("bombardier transportation","Y","Now Alstom — stable rail, integration pains","",None,""),
("volkswagen","Y","19k cuts by 2026, reportedly up to 100k being discussed","",None,""),
("delivery hero","Y","€36.21 — Uber takeover bid (€41.50/share reported); upside event but uncertainty","DHER.DE",36.21,"up"),
("bayer","Y","Glyphosate litigation overhang, stock depressed, but pharma pipeline recovering","BAYN.DE",None,"flat"),
("basf","Y","Chemical cycle weak, energy costs; solid dividend payer","BAS.DE",None,"flat"),
("covestro","Y","Acquired by ADNOC — stable owner, integration phase","",None,""),
("fresenius medical care","Y","Turnaround in progress","FME.DE",None,"flat"),
("deutsche bank","Y","Profitable again but perennial restructurer","DBK.DE",None,"flat"),
("deutsche bahn","Y","State-backed = job safety, but deep financial & infrastructure crisis","",None,""),
("schenker","Y","Sold to DSV — integration/overlap risk","",None,""),
("prosieben","Y","Media decline, MFE takeover completed — restructuring","PSM.DE",None,"down"),
("stepstone","Y","Solid business, IPO postponed, job-market cooling","",None,""),
("n26","Y","Past BaFin growth caps lifted, but still loss-making vs peers","",None,""),
("anydesk","Y","Profitable niche, but 2024 security breach hurt trust","",None,""),
("aleph alpha","Y","Pivoted away from frontier LLMs; Schwarz Group backing = runway","",None,""),
("commercetools","Y","Solid product, went through 2024 layoffs","",None,""),
("leapsome","Y","Good product, HR-tech market consolidating","",None,""),
("coachhub","Y","Well funded, but corporate-coaching budgets under pressure","",None,""),
("babbel","Y","Profitable-ish, IPO shelved","",None,""),
("taxfix","Y","Big layoffs 2022-23, since stabilized","",None,""),
("forto","Y","Unicorn but repeated layoffs; freight downturn","",None,""),
("sennder","Y","Unicorn, acquired CH Robinson EU ops; freight margins thin","",None,""),
("uniper","Y","State-rescued, now stable/profitable","UN0.DE",None,"flat"),
("suse","Y","Taken private, restructuring under EQT","",None,""),
("soundcloud","Y","Recovered but long turbulent history","",None,""),
("native instruments","Y","PE-owned, restructured","",None,""),
("innogames","Y","Profitable but MTG portfolio cuts hit sector","",None,""),
("kolibri","Y","Ubisoft-owned; parent restructuring","",None,""),
("ubisoft","Y","Parent in crisis/restructuring; German studios exposed","",None,"down"),
("gameduell","Y","Mature casual-games business","",None,""),
("gamigo","Y","Consolidator of aging games","",None,""),
("esl gaming","Y","Savvy Games owned; esports market reset","",None,""),
("trivago","Y","Small-cap, stagnant","TRVG",None,"flat"),
("hometogo","Y","Public micro-cap, profitable-ish","HTG.DE",None,"flat"),
("momox","Y","Solid re-commerce, thin margins","",None,""),
("westwing","Y","Post-COVID normalization, small profits","WEW.DE",None,"flat"),
("mytheresa","Y","Luxury slowdown","",None,""),
("flaconi","Y","ProSieben divesting commerce assets","",None,""),
("otto gmbh","Y","Huge but e-commerce margins pressured; cost programs","",None,""),
("tchibo","Y","Long-running restructuring","",None,""),
("hugo boss","Y","Solid brand, consumer weakness","BOSS.DE",None,"flat"),
("about you","Y","Acquired by Zalando — integration overlap risk","",None,""),
("just eat","Y","Taken private by Prosus — consolidation phase","",None,""),
("wayfair","Y","US e-commerce, volatile, Berlin tech hub shrunk","W.US",None,"flat"),
("huawei","Y","Solid in DE but geopolitical restrictions","",None,""),
("hp gmbh","Y","Mature hardware, global cost programs","HPQ.US",None,"flat"),
("epam","Y","Solid engineering firm, stock well off highs, demand soft","EPAM.US",None,"flat"),
("accenture","Y","Giant but running global cost cuts / AI disruption of consulting","ACN.US",None,"flat"),
("deloitte","Y","Big4 — stable but consulting demand cooling","",None,""),
("ernst & young","Y","Big4 — restructurings and partner cost cuts","",None,""),
("kpmg","Y","Big4 — stable audit, consulting cooling","",None,""),
("capco","Y","Financial consulting, project-dependent","",None,""),
("netlight","Y","Consultancy — rates under pressure","",None,""),
("reply","Y","Part of Reply S.p.A. — solid, project-driven","",None,""),
("q perior","Y","Consulting, project-driven","",None,""),
("umlaut","Y","Accenture-owned engineering consultancy","",None,""),
("mimacom","Y","Mid-size IT consultancy","",None,""),
("gft","Y","Mid-size IT services","",None,""),
("stihl","Y","Excellent family firm, but demand slump & cost program","",None,""),
("würth","Y","Solid Mittelstand giant, construction slump","",None,""),
("wurth","Y","Solid Mittelstand giant, construction slump","",None,""),
("dormakaba","Y","Stable building-tech, restructuring program","",None,""),
("siegwerk","Y","Solid family-owned inks maker","",None,""),
("kion","Y","Intralogistics cyclical, recovering","KGX.DE",None,"flat"),
("walter ag","Y","Sandvik-owned toolmaker, industrial cycle","",None,""),
("wagner group","Y","Coatings machinery, cyclical","",None,""),
("grünenthal","Y","Private pharma, opioid legacy, stable ops","",None,""),
("grunenthal","Y","Private pharma, stable ops","",None,""),
("teva","Y","Debt-heavy generics giant, improving","TEVA.US",None,"flat"),
("glaxosmithkline","Y","Solid pharma, litigation overhangs","GSK.US",None,"flat"),
("sartorius","Y","Quality biotech supplier, stock still digesting bubble","SRT3.DE",None,"flat"),
("curevac","Y","Acquired by BioNTech — jobs depend on integration","",None,""),
("paul hartmann","Y","Stable medtech, margin pressure","",None,""),
("evident","Y","Olympus spin-off under PE ownership","",None,""),
("eurowings","Y","Lufthansa group digital arm","",None,""),
("der touristik","Y","Travel conglomerate, thin margins","",None,""),
("free now","Y","Acquired by Lyft 2025 — integration phase","",None,""),
("blacklane","Y","Funded, niche premium mobility","",None,""),
("omio","Y","Survived COVID, moderate growth","",None,""),
("tourlane","Y","Funded travel startup, competitive niche","",None,""),
("roadsurfer","Y","Profitable growth story in campervans","",None,""),
("holidaypirates","Y","Mature travel-deals media","",None,""),
("dertour","Y","Travel conglomerate","",None,""),
("secret escapes","Y","Travel deals","",None,""),
("vantage towers","Y","Stable infra, KKR/GIP owned, delisted","",None,""),
("nfon","Y","Small-cap cloud telephony, slow growth","NFN.DE",None,"flat"),
("ionos","Y","Profitable hosting, boring-stable","IOS.DE",None,"flat"),
("statista","Y","Solid data business, sale process by owner","",None,""),
("researchgate","Y","Long time no major funding; niche stable","",None,""),
("idnow","Y","PE-acquired identity firm","",None,""),
("uberall","Y","Growth slowed, consolidating market","",None,""),
("dataguard","Y","Funded compliance SaaS","",None,""),
("usercentrics","Y","Solid consent-management niche","",None,""),
("knime","Y","Respected data tool, competitive AI market","",None,""),
("choco","Y","Unicorn 2022, since quiet; food-supply SaaS grind","",None,""),
("picnic","Y","Heavily funded (Edeka-backed), still loss-making expansion","",None,""),
("gorillas","Y","gone","",None,""),
("smava","Y","Credit marketplace, rate-cycle dependent","",None,""),
("clark","Y","Insurtech unicorn, quiet since 2022","",None,""),
("getsafe","Y","Insurtech, moderate scale","",None,""),
("billie","Y","B2B BNPL, decent partners (Klarna/Mondu rival)","",None,""),
("mondu","Y","B2B BNPL, funded, unproven economics","",None,""),
("ratepay","Y","Established white-label BNPL","",None,""),
("unzer","Y","PE-owned payments, restructured","",None,""),
("payabl","Y","Payments, mid-size","",None,""),
("payrails","Y","Well-funded early payments infra","",None,""),
("lemon.markets","Y","Funded brokerage API, small","",None,""),
("liqid","Y","Established digital wealth manager","",None,""),
("pair finance","Y","AI debt collection, steady niche","",None,""),
("iwoca","Y","Profitable UK SME lender, DE branch","",None,""),
("bonify","Y","Schufa-owned now — stable-ish","",None,""),
("finn","Y","Car-subscription unicorn — growth but capital-intensive, auto-adjacent","",None,""),
("auto1","Y","Profitable now, stock recovered strongly — but used-car cyclical","AG1.DE",None,"up"),
("autodoc","Y","Very profitable parts e-commerce; IPO candidate (aftermarket ≠ dying OEM auto)","",None,"up"),
("flixbus","Y","Global leader, profitable, IPO candidate — but capital intensive","",None,"up"),
("flix","Y","Global leader, profitable, IPO candidate","",None,"up"),
("emma sleep","Y","Profitable D2C leader — consumer spending soft","",None,""),
("koro","Y","Growing D2C food brand","",None,""),
("snocks","Y","Bootstrapped-ish D2C, profitable","",None,""),
("air up","Y","Hyped D2C, growth cooled","",None,""),
("alphapet","Y","Pet D2C group, steady","",None,""),
("kaufland","Y","Schwarz Group — very stable retail giant","",None,""),
("metro markets","Y","Marketplace arm of METRO","",None,""),
("douglas","Y","IPO'd, debt-heavy","",None,""),
("cybex","Y","Strong brand, Goodbaby-owned","",None,""),
("birkenstock","Y","Strong IPO on NYSE, premium brand momentum","BIRK.US",None,"up"),
("lovehoney","Y","Merged group, mature","",None,""),
("arri","Y","Legendary but film-production downturn","",None,""),
("holoplot","Y","Funded audio-tech, Sphere supplier","",None,""),
("grover deutschland","Y","see grover","",None,""),
("freeletics","Y","Mature fitness app, competitive","",None,""),
("gymondo","Y","Mature fitness, small","",None,""),
("blinkist","Y","Acquired by Go1 — stable exit","",None,""),
("stocard","Y","Acquired by Klarna","",None,""),
("scanbot","Y","Profitable SDK niche","",None,""),
("adjust","Y","AppLovin-owned mobile analytics","",None,""),
("applause","Y","US testing platform, mature","",None,""),
("contentful","Y","Unicorn, but growth slowed, layoffs happened; solid product","",None,""),
("phrase","Y","PE-owned localization","",None,""),
("awin","Y","Axel Springer affiliate network — mature/stable","",None,""),
("axel springer","Y","Profitable media giant, KKR restructuring split","",None,""),
("bertelsmann","Y","Huge diversified media — stable, slow","",None,""),
("springer nature","Y","IPO'd 2024, stable academic publishing","",None,""),
("funke","Y","Traditional media","",None,""),
("ippen","Y","Traditional media","",None,""),
("burda","Y","Traditional media, diversified","",None,""),
("gruner","Y","Traditional media","",None,""),
("mckinsey","G","Elite consultancy — very selective, financially rock-solid","",None,""),
# ---- Known GREEN ----
("amazon","G","Global top performer, strong DE presence","AMZN.US",None,"up"),
("google","G","Global top performer","GOOGL.US",None,"up"),
("microsoft","G","Global top performer; stock −21% 1yr on AI-capex jitters","MSFT.US",None,"down"),
("apple","G","Global top performer","AAPL.US",None,"up"),
("facebook","G","Meta — record profits, AI push","META.US",None,"up"),
("salesforce","G","Global SaaS leader; stock −33% 1yr on AI-disruption fears","CRM.US",None,"down"),
("cisco","G","Stable networking giant","CSCO.US",None,"flat"),
("ibm","G","Solid AI/consulting business; stock −24% 1yr after record 2025 run","IBM.US",None,"down"),
("dell gmbh","G","AI-server boom beneficiary","DELL.US",None,"up"),
("grammarly","G","Profitable AI-writing leader, well capitalized","",None,""),
("sonarsource","G","Profitable dev-tools unicorn","",None,""),
("wolt","G","DoorDash-owned, aggressive growth in Europe","DASH.US",None,"up"),
("sap leanix","G","SAP-owned, growing EAM product","",None,""),
("sap signavio","G","SAP-owned process-mining suite","",None,""),
("sap fioneer","G","SAP JV for financial services — stable niche","",None,""),
("sap se","G","€138 (-30% YTD after AI-spend jitters) but Europe's most valuable software firm; Q2 due 23 Jul; Morningstar FV €265","SAP.DE",138.26,"down"),
("sap ","G","Part of SAP ecosystem","SAP.DE",138.26,"down"),
("siemens healthcare","G","Healthineers — profitable medtech leader","SHL.DE",None,"flat"),
("siemens","G","Record profits, industrial-software powerhouse","SIE.DE",None,"up"),
("infineon","G","Europe's chip champion; AI/power semis demand","IFX.DE",None,"up"),
("airbus","G","Record order backlog, defense boom","AIR.DE",None,"up"),
("rheinmetall","G","Defense order boom intact, but stock in sharp correction: −46% 1yr from bubble highs","RHM.DE",None,"down"),
("hensoldt","G","Defense electronics boom","HAG.DE",None,"up"),
("helsing","G","Defense-AI unicorn valued ~$14B ($694M Series D) — Germany's hottest startup","",None,"up"),
("quantum systems","G","Defense-drone unicorn (2025), rapidly scaling","",None,"up"),
("isar aerospace","G","Unicorn 2025, first launches done, defense/space tailwind","",None,"up"),
("ohb","G","Established space prime, defense tailwind","",None,"up"),
("the exploration company","G","Raised €150M+; ESA cargo contracts","",None,"up"),
("celonis","G","Process-mining decacorn (~$13B), Munich flagship","",None,"up"),
("personio","G","HR unicorn ~$8.5B, Munich flagship","",None,"up"),
("deepl se","G","AI translation unicorn ~$2B+, profitable growth","",None,"up"),
("n8n","G","Unicorn Oct 2025 ($2.5B, $180M Series C led by Accel); AI workflow automation","",None,"up"),
("parloa","G","Unicorn May 2025 ($1B); AI contact-center agents","",None,"up"),
("qonto","G","French fintech unicorn, profitable trajectory","",None,"up"),
("klarna","G","IPO completed on NYSE; profitable again","KLAR.US",None,"up"),
("sumup","G","Fintech giant (~$8B+), profitable","",None,"up"),
("trade republic","G","Unicorn ~€5B+, full bank licence, millions of customers","",None,"up"),
("scalable capital","G","Unicorn, broker/wealth growth","",None,"up"),
("raisin","G","Profitable savings marketplace unicorn","",None,"up"),
("upvest","G","Well-funded (BlackRock-backed) investment API","",None,"up"),
("hawk","G","AML-AI, strong funding (Series C)","",None,"up"),
("getyourguide","G","Unicorn ~$2B, travel rebound, strong growth","",None,"up"),
("zalando","G","€26.62, strong recovery (+10% in a week); profitable market leader, absorbed About You","ZAL.DE",26.62,"up"),
("zooplus","G","Private (H&F/EQT), profitable pet-commerce leader","",None,""),
("redcare pharmacy","G","E-pharmacy leader, e-Rx growth story","RDC.DE",None,"up"),
("scout24","G","Highly profitable classifieds; stock −38% 1yr correction","G24.DE",None,"down"),
("adidas","G","Turnaround delivered; brand momentum strong","ADS.DE",None,"up"),
("allianz","G","Record profits, fortress balance sheet","ALV.DE",None,"up"),
("munich re","G","Record profits, reinsurance pricing strong","MUV2.DE",None,"up"),
("hannover re","G","Top-tier reinsurer, record results","HNR1.DE",None,"up"),
("deutsche borse","G","Structurally profitable exchange operator","DB1.DE",None,"up"),
("deutsche boerse","G","Structurally profitable exchange operator","DB1.DE",None,"up"),
("deutsche telekom","G","T-Mobile US cash machine; stock strong","DTE.DE",None,"up"),
("dhl","G","Global logistics leader, stable dividend","DHL.DE",None,"flat"),
("kuehne","G","Global logistics top-3, very profitable","KNIN.SW",None,"flat"),
("hapag","G","Cash-rich shipping giant (volatile rates)","HLAG.DE",None,"flat"),
("rwe ag","G","Renewables giant, solid balance sheet","RWE.DE",None,"flat"),
("e.on","G","Grid & retail energy — regulated, stable","EOAN.DE",None,"up"),
("vattenfall","G","Swedish state-owned utility — very stable","",None,""),
("tennet","G","Dutch state-owned grid operator — massive investment program, very stable","",None,""),
("sungrow","G","Global solar-inverter leader","",None,"up"),
("instagrid","G","Well-funded portable-power leader, strong growth","",None,"up"),
("proxima fusion","G","€130M+ raised — Europe's leading fusion startup","",None,"up"),
("egym","G","Fitness-tech unicorn (2025), profitable growth, IPO candidate","",None,"up"),
("staffbase","G","Employee-comms unicorn, steady enterprise growth","",None,"up"),
("cognigy","G","Acquired by NICE for ~$955M (2025) — strong exit, growing product","",None,"up"),
("sosafe","G","Fast-growing security-awareness scale-up","",None,"up"),
("think cell","G","Highly profitable bootstrapped software","",None,""),
("checkmk","G","Profitable monitoring software, hiring steadily","",None,""),
("qdrant","G","Well-funded vector-DB (AI infrastructure wave)","",None,"up"),
("quantco","G","Data-science unicorn, profitable projects","",None,"up"),
("prior labs","G","Hot AI foundation-model startup (tabular AI), top-tier seed","",None,"up"),
("aignostics","G","Strong Series B, pathology-AI leader","",None,"up"),
("kittl","G","Fast-growing design platform, strong Series B/C","",None,"up"),
("langdock","G","Fast-growing enterprise-AI startup, strong investors","",None,"up"),
("tacto","G","Well-funded procurement-AI (Sequoia-backed)","",None,"up"),
("biontech","G","Cash fortress (~€17B), oncology pipeline","BNTX.US",None,"flat"),
("boehringer","G","Private pharma powerhouse, record revenues","",None,""),
("roche","G","Global pharma leader","",None,""),
("novartis","G","Global pharma leader","NVS.US",None,"up"),
("sanofi","G","Global pharma leader","SNY.US",None,"flat"),
("abbvie","G","Global pharma leader","ABBV.US",None,"up"),
("abbott","G","Global medtech leader","ABT.US",None,"up"),
("gilead","G","Profitable biopharma","GILD.US",None,"up"),
("johnson & johnson","G","Global healthcare leader","JNJ.US",None,"up"),
("merck kgaa","G","Diversified science giant","MRK.DE",None,"flat"),
("merz","G","Private aesthetics/pharma, profitable","",None,""),
("miltenyi","G","Private biotech-tools champion, expanding","",None,""),
("eppendorf","G","Lab-tech champion","",None,""),
("carl zeiss","G","Optics world leader (semiconductor optics boom)","",None,"up"),
("schott","G","Specialty-glass leader; Pharma arm IPO'd successfully","",None,""),
("heraeus","G","Family-owned tech-materials giant","",None,""),
("freudenberg","G","Diversified family giant, very stable","",None,""),
("henkel","G","Consumer/adhesives giant, solid","HEN3.DE",None,"flat"),
("linde","G","World's largest industrial-gas firm, stock near highs","LIN.US",None,"up"),
("festo","G","Automation family champion","",None,""),
("liebherr","G","Family-owned machinery giant","",None,""),
("hilti","G","Family-owned tools champion","",None,""),
("atlas copco","G","Swedish industrial champion","",None,"up"),
("fanuc","G","Japanese robotics leader","",None,""),
("john deere","G","Global agri-tech leader","DE.US",None,"up"),
("cargill","G","World's largest agri trader","",None,""),
("3m","G","Diversified tech giant (post-litigation recovery)","MMM.US",None,"up"),
("abb","G","Electrification/automation leader, stock strong","ABBN.SW",None,"up"),
("schneider electric","G","Electrification leader, stock strong","",None,"up"),
("texas instruments","G","Analog-chip leader","TXN.US",None,"flat"),
("te connectivity","G","Connector leader","TEL.US",None,"up"),
("thermo fisher","G","Lab giant","TMO.US",None,"flat"),
("agilent","G","Lab instruments leader","A.US",None,"flat"),
("beckman coulter","G","Danaher-owned diagnostics","",None,""),
("stryker","G","Medtech leader","SYK.US",None,"up"),
("olympus","G","Endoscopy leader","",None,""),
("iqvia","G","Clinical-data leader","IQV.US",None,"flat"),
("gea group","G","Food-machinery leader, stock strong","G1A.DE",None,"up"),
("körber","G","Diversified family tech group","",None,""),
("korber","G","Diversified family tech group","",None,""),
("voith","G","Family engineering giant","",None,""),
("knauf","G","Family building-materials giant","",None,""),
("grohe","G","Lixil-owned bath leader","",None,""),
("sick ag","G","Sensor-tech champion","",None,""),
("exyte","G","Chip-fab construction boom","",None,"up"),
("giesecke","G","Banknote/security-tech, stable","",None,""),
("rohde & schwarz","G","Private test/defense electronics champion — defense boom","",None,"up"),
("heidelberg materials","G","Stock at record highs","HEI.DE",None,"up"),
("essity","G","Hygiene giant","",None,""),
("reckitt","G","Consumer health giant","",None,""),
("red bull","G","Money-printing beverage empire","",None,""),
("mars gmbh","G","Private consumer giant","",None,""),
("döhler","G","Private ingredients champion","",None,""),
("dohler","G","Private ingredients champion","",None,""),
("intersnack","G","Private snacks giant","",None,""),
("ikea","G","Retail giant, very stable","",None,""),
("schwarz","G","Lidl/Kaufland owner — Europe's biggest retailer; big tech investments","",None,""),
("otto group","G","see otto","",None,""),
("hp gmbh x","G","-","",None,""),
("max planck","G","World-class research society — very stable public employer","",None,""),
("fraunhofer","G","Applied-research powerhouse — stable public employer","",None,""),
("helmholtz","G","Public research — stable","",None,""),
("helmhotz","G","Public research — stable","",None,""),
("leibniz","G","Public research — stable","",None,""),
("german aerospace","G","DLR — public research, defense/space tailwind","",None,""),
("desy","G","Public research — stable","",None,""),
("european xfel","G","Public research — stable","",None,""),
("embl","G","Intergovernmental research — stable","",None,""),
("european central bank","G","EU institution — maximum stability, top pay","",None,""),
("european patent office","G","IGO — top pay, maximum stability","",None,""),
("german cancer research","G","Public research — stable","",None,""),
("forschungszentrum","G","Public research — stable","",None,""),
("institute of molecular biology","G","Public research — stable","",None,""),
("karlsruhe institute","G","University — stable public employer","",None,""),
("rwth","G","University — stable public employer","",None,""),
("technical university","G","University — stable public employer","",None,""),
("arup","G","Global engineering consultancy, stable","",None,""),
("transporeon","G","Trimble-owned logistics software","",None,""),
("4flow","G","Profitable logistics-software champion, steady hiring","",None,""),
("amboss","G","Profitable medical-knowledge platform","",None,""),
("audibene","G","WS-Audiology backed hearing leader","",None,""),
("brainlab","G","Profitable surgical-tech champion","",None,""),
("ada health","Y","Health-AI pioneer, funding quieter lately","",None,""),
("sixt","G","Family-led mobility champion; stock −28% 1yr","SIX2.DE",None,"flat"),
("zeal network","G","Profitable lottery-tech","TIM.DE",None,"up"),
("fresenius kabi","G","Stable pharma/nutrition arm of Fresenius","FRE.DE",None,"flat"),
("gigs","G","YC/Google-backed eSIM platform, strong funding","",None,"up"),
]

TECH_INDUSTRIES = ["software development","technology, information and internet","it services and it consulting",
 "information services","internet","computer games","mobile gaming apps","computer and network security",
 "data infrastructure and analytics","information technology & services","internet marketplace platforms",
 "embedded software products","desktop computing software products","mobile computing software products",
 "social networking platforms","media production","advertising services","marketing services","financial services",
 "technology, information and media","business intelligence platforms"]

AUTO_WORDS = ["automotive","motor vehicle"]

def matches(pat, n):
    # Anchor the pattern at a token boundary so a curated name only matches when it
    # actually starts a word — e.g. "linde" must not match inside "splinde".
    return re.search(r"(?<![a-z0-9])" + re.escape(pat), n) is not None

def classify(name, industry, summary):
    n = norm(name)
    ind = (industry or "").lower()
    for pat, tier, note, tick, price, trend in C:
        if matches(pat, n):
            return tier, note, tick, price, trend, "curated"
    if any(w in ind for w in AUTO_WORDS):
        return "R", "Automotive sector — structural decline in Germany (layoff wave across OEMs & suppliers)", "", None, "", "rule"
    toks = n.split()
    if (toks and toks[-1] == "ug") or " ug " in n+" " or n.endswith(" ug"):
        return "R", "Micro-startup (UG) — minimal capital base, high risk", "", None, "", "rule"
    if any(t in ind for t in TECH_INDUSTRIES):
        return "R", "Early/unknown-stage tech — no public financials or growth signals; research before applying", "", None, "", "rule"
    return "Y", "Established mid-market company — limited public data, likely stable but verify", "", None, "", "rule"


# ticker -> (price, currency, 1yr%, 3mo%)   source: finanzen.net index lists, 20-21 Jul 2026
PRICES = {
"SAP.DE":(138.26,"€",-47.77,-11.73),"ZAL.DE":(28.35,"€",-0.25,19.01),"TMV.DE":(5.84,"€",-40.66,12.27),
"HFG.DE":(3.71,"€",-57.42,-19.57),"DHER.DE":(38.44,"€",None,None),"ADS.DE":(181.50,"€",-12.00,23.70),
"AIR.DE":(191.70,"€",4.28,8.27),"ALV.DE":(422.80,"€",22.37,8.44),"BAS.DE":(48.07,"€",14.22,-8.01),
"BAYN.DE":(47.31,"€",75.14,17.91),"BMW.DE":(58.34,"€",-29.91,-30.49),"CON.DE":(71.34,"€",-3.91,6.80),
"DTG.DE":(42.50,"€",5.65,-2.57),"DBK.DE":(30.66,"€",19.26,6.66),"DB1.DE":(255.20,"€",-2.76,-1.61),
"DTE.DE":(27.09,"€",-10.82,-8.38),"DHL.DE":(56.22,"€",45.64,13.48),"EOAN.DE":(19.25,"€",19.99,2.31),
"FRE.DE":(43.00,"€",2.05,-6.48),"FME.DE":(42.27,"€",-8.05,6.75),"G1A.DE":(59.45,"€",1.01,-4.21),
"HNR1.DE":(253.60,"€",-4.06,-7.47),"HEI.DE":(170.10,"€",-12.19,-11.27),"HEN3.DE":(74.56,"€",10.44,12.06),
"IFX.DE":(64.00,"€",67.02,30.18),"MBG.DE":(45.14,"€",-11.34,-13.58),"MRK.DE":(134.95,"€",23.24,15.02),
"MUV2.DE":(516.60,"€",-10.11,-8.71),"RHM.DE":(990.30,"€",-46.38,-34.18),"RWE.DE":(58.02,"€",53.55,0.18),
"G24.DE":(72.45,"€",-38.21,4.64),"SIE.DE":(265.15,"€",18.00,6.82),"SHL.DE":(35.35,"€",-23.83,-9.74),
"AG1.DE":(25.12,"€",2.84,20.17),"HAG.DE":(75.20,"€",None,None),"BOSS.DE":(38.02,"€",-8.63,0.40),
"IOS.DE":(30.60,"€",None,None),"KGX.DE":(39.86,"€",None,None),"PUM.DE":(29.30,"€",30.90,11.12),
"SRT3.DE":(237.40,"€",18.67,1.93),"8TRA.DE":(35.42,"€",20.50,13.80),"EVT.DE":(3.56,"€",-53.86,-39.01),
"RDC.DE":(68.25,"€",-36.65,34.07),"SIX2.DE":(70.95,"€",-27.74,-7.73),
"AMZN.US":(249.99,"$",11.41,1.86),"GOOGL.US":(351.99,"$",89.85,4.05),"MSFT.US":(402.29,"$",-21.51,-4.05),
"AAPL.US":(326.59,"$",60.48,26.89),"META.US":(645.85,"$",-8.48,-5.31),"CRM.US":(173.79,"$",-33.03,-3.15),
"CSCO.US":(110.70,"$",66.67,33.72),"IBM.US":(213.00,"$",-24.34,-13.15),"INTC.US":(97.06,"$",322.59,44.72),
"TSLA.US":(369.57,"$",17.46,-2.04),"TXN.US":(284.07,"$",34.47,31.34),"JNJ.US":(248.82,"$",57.09,12.47),
"GILD.US":(133.21,"$",27.63,2.53),"MMM.US":(159.11,"$",5.97,11.15),"LIN.US":(512.05,"$",12.32,7.31),
"DASH.US":(189.02,"$",-22.24,2.12),
}
# Job counts are fetched LIVE per company from the employer's own ATS (see
# fetch_jobs.py) and counted for Germany only — no hardcoded numbers.
#
# KNOWN_ATS maps a normalized-name token pattern to the company's real public
# ATS board, for notable employers whose "Career Page" in the CSV is a custom
# landing page (so the ATS can't be auto-detected from that URL). Slugs were
# verified live. Companies not listed here are queried via their CSV career URL
# if it points at a supported ATS; everything else shows "—" (never a guess).
KNOWN_ATS = {
"helsing":"https://boards.greenhouse.io/helsing",
"sumup":"https://boards.greenhouse.io/sumup",
"celonis":"https://boards.greenhouse.io/celonis",
"getyourguide":"https://boards.greenhouse.io/getyourguide",
"deepl se":"https://jobs.ashbyhq.com/deepl",
"staffbase":"https://boards.greenhouse.io/staffbase",
"parloa":"https://boards.greenhouse.io/parloa",
"raisin":"https://boards.greenhouse.io/raisin",
"contentful":"https://boards.greenhouse.io/contentful",
"tacto":"https://jobs.ashbyhq.com/tacto",
"kittl":"https://jobs.ashbyhq.com/kittl",
"sosafe":"https://jobs.ashbyhq.com/sosafe",
"gigs":"https://boards.greenhouse.io/gigs",
"qonto":"https://jobs.ashbyhq.com/qonto",
"sonarsource":"https://jobs.lever.co/sonarsource",
"amboss":"https://jobs.ashbyhq.com/amboss",
"proxima fusion":"https://jobs.ashbyhq.com/proxima-fusion",
"prior labs":"https://jobs.ashbyhq.com/prior-labs",
"hawk":"https://jobs.ashbyhq.com/hawk",
"wolt":"https://boards.greenhouse.io/wolt",
"n8n":"https://jobs.ashbyhq.com/n8n",
"trade republic":"https://boards.greenhouse.io/traderepublic",
"forto":"https://jobs.ashbyhq.com/forto",
"choco":"https://jobs.ashbyhq.com/choco",
"commercetools":"https://boards.greenhouse.io/commercetools",
"flixbus":"https://boards.greenhouse.io/flix",
"langdock":"https://jobs.ashbyhq.com/langdock",
}

def board_url_for(nrm, career):
    """The URL to query for a company: its curated ATS board if known, else its
    CSV career page (used only if that page itself points at a supported ATS)."""
    nw = nrm.split()
    for pat, url in KNOWN_ATS.items():
        if all(w in nw for w in pat.split()):
            return url
    return career

def calc_score(tier, note, price, yr1, mo3, jobs):
    s = {"G":70,"Y":50,"R":25}[tier]
    nl = note.lower()
    if yr1 is not None: s += max(-8, min(8, yr1/10))
    if mo3 is not None: s += max(-4, min(4, mo3/8))
    for kw,b in [("decacorn",8),("unicorn",6),("record",4),("leader",3),("champion",3),("giant",3),
                 ("powerhouse",3),("profitable",3),("public research",4),("university",4),
                 ("maximum stability",4),("defense",3),("stable",2),("boom",2),
                 ("crisis",-4),("insolven",-8),("layoff",-4),("job cuts",-4),("restructur",-3),("toxic",-3),
                 ("correction",-3),("jitters",-2)]:
        if kw in nl: s += b
    if price and price > 100: s += 2
    if jobs: s += 3 if jobs >= 50 else (2 if jobs >= 10 else 1)
    lo, hi = {"G":(60,98),"Y":(38,72),"R":(12,45)}[tier]
    return int(round(max(lo, min(hi, s))))

rows = list(csv.DictReader(open(SRC, encoding="utf-8-sig")))

# --- Pass 1: dedupe by normalized name -------------------------------------
records, seen = [], set()
for r in rows:
    name = (r.get("Company") or "").strip()
    if not name or norm(name) in seen:
        continue
    seen.add(norm(name))
    records.append(r)

# --- Live jobs: query each company's ATS for Germany-only open positions ----
# Decide which URL to query per company (curated board or CSV career page),
# fetch them all live, and fall back to the last cached result on any failure
# so a transient outage never blanks a company that worked yesterday.
CACHE = os.path.join(OUT_DIR, "jobs_cache.json")
board_of = {}
for r in records:
    name = (r.get("Company") or "").strip()
    bu = board_url_for(norm(name), (r.get("Career Page") or "").strip())
    if bu and fetch_jobs.detect(bu):
        board_of[name] = bu

cache = {}
if os.path.exists(CACHE):
    try: cache = json.load(open(CACHE))
    except Exception: cache = {}

if os.environ.get("FETCH_JOBS", "1") != "0":
    try:
        live = fetch_jobs.resolve_many(sorted(set(board_of.values())))
        for url, res in live.items():          # keep good cached value on a failed fetch
            if res and res.get("de") is None and cache.get(url, {}).get("de") is not None:
                live[url] = cache[url]
        cache.update({u: v for u, v in live.items() if v})
        json.dump(cache, open(CACHE, "w"), ensure_ascii=False, indent=0)
    except Exception as e:
        print("live job fetch failed, using cache:", e)

_ok = sum(1 for u in board_of.values() if (cache.get(u) or {}).get("de") is not None)
print(f"jobs: {len(board_of)} companies on a supported ATS, {_ok} with a live count")

# --- Pass 2: build output ---------------------------------------------------
out = []
for r in records:
    name = (r.get("Company") or "").strip()
    tier, note, tick, price, trend, src = classify(name, r.get("Industry (Linkedin)",""), r.get("Summary",""))
    cur, yr1, mo3 = "€", None, None
    if tick in PRICES:
        price, cur, yr1, mo3 = PRICES[tick]
        if yr1 is not None:
            trend = "up" if (yr1 > 10 or (mo3 or 0) > 15) else ("down" if (yr1 < -10 or (mo3 or 0) < -15) else "flat")
    jobs = jobsAll = None; jobsUrl = ""
    info = cache.get(board_of.get(name))
    if info and info.get("de") is not None:
        jobs = info["de"]
        g = info.get("global")
        jobsAll = g if (g is not None and g != jobs) else None
        jobsUrl = board_of[name]
    out.append({
        "n": name, "t": tier,
        "s": calc_score(tier, note, price, yr1, mo3, jobs),
        "why": note, "src": src,
        "ind": (r.get("Industry (Linkedin)") or "").strip(),
        "city": (r.get("Place") or "").strip(),
        "visa": (r.get("Visa / Relocation Support") or "").strip(),
        "career": (r.get("Career Page") or "").strip(),
        "li": (r.get("Linkedin Page") or "").strip(),
        "gd": (r.get("Glassdoor") or "").strip(),
        "ku": (r.get("Kununu") or "").strip(),
        "tick": tick, "price": price, "cur": cur, "yr1": yr1, "mo3": mo3, "trend": trend,
        "jobs": jobs, "jobsAll": jobsAll, "jobsUrl": jobsUrl,
        "sum": (r.get("Summary") or "").strip(),
    })

counts = {"G":0,"Y":0,"R":0}
for c in out: counts[c["t"]] += 1
print("total", len(out), counts)

json.dump(out, open(f"{OUT_DIR}/companies.json","w"), ensure_ascii=False)
tpl = open(f"{OUT_DIR}/template.html", encoding="utf-8").read()
html = tpl.replace("/*__DATA__*/", "const DATA=" + json.dumps(out, ensure_ascii=False) + ";")
html = html.replace("__UPDATED__", datetime.date.today().isoformat())
open(f"{OUT_DIR}/index.html","w", encoding="utf-8").write(html)
print("index.html written", len(html))
