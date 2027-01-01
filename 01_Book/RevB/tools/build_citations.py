"""Write citations.tex (\\defsrc{label}{library ID}) from tools/citemap.csv plus local aliases.
Unresolved labels are left undefined so the book prints a red 'ID?' at every use."""
import csv, pathlib
here = pathlib.Path(__file__).resolve().parent
ALIASES = {  # short keys used in Revision B text that are not verbatim Rev A labels
    "VUB HIL HEV EVT": "L04-025", "Wramner PhD": "L01-008", "van Druten, Zero Inertia": "L03-108",
    # Part II sources (cited by short name; IDs from 02_Library/manifest_all.csv)
    "Kim 2018": "L05-025", "KISSsoft manual": "L07-014", "Shoberg 1999": "L07-081",
    "NSK technical report": "L07-053", "Timken engineering manual": "L07-051", "Novak 2015": "L07-056",
    "Marsh 2013": "L09-030", "Thor 2013": "L07-068", "Ramsey 2025": "L07-050", "Roth 2025": "L12-047",
    "MESYS bearing manual": "L07-077", "VDI 2230 contents": "L07-082",
    "Abrahamsson 2025": "L07-066", "NTN catalogue": "L07-054", "Alexsson 2021": "L08-038",
    "MESYS shaft manual": "L07-076", "Lazovic 2024": "L05-048", "Stirling 2023": "L07-057",
    "Needelman and Zaretsky 2014": "L07-061", "Oswald 2012": "L05-077", "NSK EV bearing 2026": "L10-084",
    "NSK Motion and Control 34": "L10-074", "Parker 1983": "L05-075",
    "Townsend and Zaretsky 1982": "L07-022", "Krantz 2000": "L05-084", "Errichello 2020": "L07-027",
    "Tobie 2007": "L07-026", "Dinner 2021": "L07-008", "Guntner 2018": "L07-028", "Loethman 2026": "L12-048",
    "Horimoto 2019": "L12-061", "Heuer 2011": "L12-038", "Hemsath 2022": "L12-040",
    "Winkelmann 2009": "L07-089", "Krajnik 2021": "L12-068", "Artz 2023": "L12-042",
    "Lung 2016": "L07-087", "Frazer 2007": "L07-088", "Ovako 16MnCr5": "L07-069", "Ovako 20MnCr5": "L07-070",
    "Ovako 18CrNiMo7-6": "L07-071", "Ovako 42CrMo4": "L07-074",
    "Rinaldo 2018": "L07-009", "Kissling 2014": "L07-010", "Palmer and Fish 2012": "L07-032", "Hotait 2008": "L07-078",
    "Hein 2017": "L05-017", "Cura 2015": "L11-091", "Vietze 2024": "L11-018", "McVittie and Errichello 1990": "L11-017",
    # Part I re-review (2026-11-01) and Part III sources
    "Stockinger 2020": "L05-009", "Stockinger 2023": "L06-080",
    # Part V (chapters 15-17)
    "Bhat and Malghan 2016": "L02-009", "Guo 2024": "L02-033", "Pump-controlled DCT 2020": "L02-058", "Hengst 2022": "L02-038", "Piracha 2024": "L02-010", "Piracha 2020": "L05-005", "Bak 2021": "L02-037", "Leister 2020": "L02-019", "Pointner-Gabriel 2023": "L02-034", "Liu 2023b": "L02-045", "Yagi 2015": "L02-050", "Bakan 2015": "L02-054", "Zou 2022": "L01-060", "Hermansson and Moparthi 2016": "L04-001", "Cihak-Bayr 2023": "L05-097", "Diachuk and Easa 2022": "L01-054",  # BACKLOG 62
    # Library uptake 2026-11-02 (Parts I-V; 05_Evidence/Library_2026-11-02_uptake.md)
    "Albers 1994": "L06-082", "Kooy 1994": "L06-087", "Reik 1998": "L06-085", "Albers and Herbst 1998": "L06-096",
    "Zink and Shead 1998": "L06-096", "Fischer and Berger 1998": "L06-096", "Middelmann 1998": "L06-096", "Reik CTI": "L06-086",
    "Schaeffler 2010a": "L06-090", "Schaeffler 2010b": "L06-091", "INA 2007": "L06-092", "Li 2017": "L06-095", "Yang 2014": "L06-098",
    "Moawad and Rousseau 2012": "L12-072", "Laruelle 2017": "L11-108", "Rigaud 2020": "L11-104", "Tangasawi 2007": "L11-106",
    # Part IX (chapters 30-33; lane B, 2026-11-07). One label per document; pack sources map to pack source IDs.
    "Boka 2011": "L08-001", "Boka 2010": "L08-003", "Aljawabrah 2023": "L08-005", "Stockhammer 2026": "L08-015", "Fahlgren 2024": "L08-018",
    "Giani 2013": "L08-060", "Sachs 1981": "L08-030", "Shetler 1984": "L08-031", "Honda 2017": "L08-032", "Holinger RD6-S": "L08-054",
    "Zeroshift 2010": "L08-021", "Zeroshift 2016": "L08-022", "Zeroshift 2009": "L08-023", "Zeroshift 2001": "L08-024",
    "Xtrac 2013": "L08-025", "Xtrac 2008": "L08-026", "QinetiQ 2020": "L08-027", "Honda 2013": "L08-028", "Ferrari 2011": "L08-029", "Jasny 2023": "L08-078",
    "FIA F1 2026": "L08-049", "FIA WEC D0041": "L08-058", "FIA LMGT3 2024": "L08-056",
    "Kalare 2015": "L08-050", "AP Racing metallic 2018": "L08-051", "AP Racing carbon 2018": "L08-052", "AP Racing high performance 2018": "L08-053",
    "Tilton 1989": "L08-061", "JLR 2017": "L08-072",
    "Grunbaum 2018": "L08-033", "Hughes 2002": "L08-034", "Witonis 2013": "L08-035", "Hart 2014": "L08-036", "Simpson 1959": "L08-037",
    "Lenco parts list": "L08-048", "McFadden 1995": "L08-020", "McFadden 1998": "L08-068", "Hammond 2000": "L08-062", "Tobler 1989": "L08-063",
    "Rossler 2007": "L08-064", "Callis 2006": "L08-065", "Ward 2008": "L08-066", "Reid 1997": "L08-067",
    "Massel 2002a": "L08-069", "Massel 2002b": "L08-070", "Souza 1998": "L08-071",
    "Powerglide manual": "C08-007", "Powerglide handbook": "C08-008", "TH400 manuals": "C08-009", "NHRA rulebook": "C08-010",
    "Lenco CS2": "B12-S01", "Lenco technical": "B12-S03", "Lenco overview": "B12-S04", "Lenco shifters": "B12-S05", "Lenco about": "B12-S14",
    "Lenco CS3 timing": "B12-S07", "Lenco ST1200": "B12-S11", "Lencodrive": "B12-S12", "Liberty's Gears": "B12-S15", "Bruno's BRT": "B12-S16",
    "Lenco CS1": "B12-S09", "Lenco CS4": "B12-S10",
    "Hewland LLS-200": "B13-S01", "Hewland LWS-200": "B13-S02", "Hewland RGT-200": "B13-S03", "Xtrac P1152": "B13-S05", "Xtrac P1159": "B13-S06",
    "Xtrac P1293": "B13-S07", "Xtrac P1276": "B13-S08", "Xtrac IVA": "B13-S09", "Xtrac ESA": "B13-S10",
    # Part VIII (chapters 26-29; lane B, 2026-11-07). One label per document; pack sources map to pack source IDs.
    "Stadtfeld 2016": "L09-016", "Stadtfeld 2011": "L09-013", "Stadtfeld 2020a": "L09-028", "Stadtfeld 2020b": "L09-024",
    "Ayrancilar 2023": "L09-032", "AAM 2012": "L07-097", "Joachim 2012": "L09-019", "Wirth 2013": "L09-017",
    "Masseth and Kolivand 2008": "L09-022", "Gosselin 2020": "L09-023",
    "Gadola 2021": "L09-034", "Guilin 2025": "L09-095", "Olle Bernades 2012": "L09-036", "Bozdemir 2013": "L09-037",
    "Johansson 2026": "L09-038", "Carlsson 2011": "L09-035", "Gleasman 1958": "L09-046", "Rolt 1971": "L09-084",
    "Ando 2014": "L09-055", "Sakai 2016": "L09-056", "Nakaoka 2020": "L09-057", "JTEKT 2023": "L09-058", "Koyo 2014": "L09-059",
    "Mansson 2020": "L09-060", "Feng 2019": "L09-061", "Strobl 2024": "L09-062", "Winterfeldt 2025": "L09-068", "Berge 2011": "L09-070",
    "Lageras 2008": "L09-071", "Kindratskyi 2014": "L09-072", "Ohno 2003": "L09-076", "Cring 2003": "L09-077", "Mita 2009": "L09-078",
    "Iida 2001": "L09-079", "Ginther 2007": "L09-080", "Brenner 2012": "L09-081", "Harriman 2022": "L09-082", "Ekonen 2013": "L09-083",
    "EP 1510715": "L09-085", "Audi ultra": "L09-094", "VW Gen IV": "L09-099", "Volvo DEM": "L09-100", "Houshangi 2025": "L09-107",
    "Jain 2021": "L09-040", "GB 1475141": "C09-031", "ATTESA 1990": "C09-022", "GKN ETM 2004": "C09-023", "ITM 3e 2007": "C09-024",
    "SAE 2008-01-0303": "C09-025", "SAE J2490": "C09-027", "SAE J3210": "C09-028", "SAE J3011": "C09-029",
    "Focus RS SAE": "B11-S21", "Focus RS carsales": "B11-S22", "GKN Evoque": "B11-S18", "BorgWarner 2019": "B11-S14",
    "Barlage 2016": "B11-S01", "Honda i-VTM4": "B11-S17",
    "Gullstrand 2017": "L09-074", "Showalter 1993": "L09-086", "Williams 2001": "L09-087", "Mizon 2006": "L09-088",
    "Williams 1997": "L09-089", "Sullivan 2002": "L09-090", "Armfield 2009": "L09-091", "Luka 2021": "L09-092",
    "Villella 2008": "L09-052", "Walter 2019": "L09-053", "Woo 2021": "L09-054", "SAE 2002-01-1046": "C09-003",
    # Part VII (chapters 22-25; writer agents, merged by lane B). One label per document; pack sources map to pack source IDs.
    "Crecelius 2021": "L12-019", "Marano 2021": "L09-026", "Ueberbacher 2026": "L10-024", "Amine 2026": "L10-015",
    "Senatore 2026": "L10-026", "Narita 2026": "L10-054", "Montonen 2019": "L10-031", "Swami Narayan 2020": "L10-080",
    "Ongaro 2019": "L10-082", "Blomqvist 2020": "L10-061", "Ozpineci 2015": "L10-009", "Rosenberger 2025": "L04-058",
    "DOE Electrification 2018": "L10-008", "DOE Electrification 2022": "L10-073", "Lutsey 2019": "L12-070",
    "Robinette 2026": "L10-017", "Huang 2020": "L01-038", "Ahssan 2020": "L04-033", "Jeong 2023": "L04-046",
    "Meng 2021": "L04-016", "Lacock 2023": "L04-054", "Abrahamsson 2019": "L10-063", "Kaneko 2021": "L10-075",
    "Brauer 2025": "L10-047", "He 2012": "L06-023", "Zhao and Tang 2019": "L10-011", "Miroschnitschenko 2025": "L05-023",
    "Hohn 2020": "L10-087", "Petrov 2021": "L10-086", "Zhong 2022": "L10-088", "Kalns 1981": "L10-059",
    "Porsche 2019a": "B10-S01", "Porsche 2019b": "B10-S04", "Porsche 2019c": "B10-S02", "Porsche 2019d": "B10-S03", "Audi 2021": "B10-S06",
    "Yang 2018": "L04-008", "Chen 2020": "L10-018", "Burress 2015": "L10-071", "Burress 2016": "L10-038", "FEV 2011": "L12-003",
    "Upendra 2014": "L02-006", "Li 2022": "L10-023", "Wang 2026": "L10-025", "Norman 2019": "L10-069",
    "NSK Motion and Control 32": "L10-075", "NTN Technical Review 89": "L10-098", "Lee 2023b": "L05-015", "Tawfiq 2023": "L10-052",
    "Hwang 2026": "L10-020", "Puchtler 2024": "L10-028", "Bennion 2015": "L10-043", "Yang 2024": "L10-029", "Townsend 1985": "L05-095",
    "Lokhande 2025": "L10-019", "Delgado 2017": "L05-087", "Sonnad 2023": "L11-083", "Barglik 2025": "L10-053",
    "Bahuguna 2021": "L10-065", "Garcia Tuero 2022": "L05-036", "Yan 2024": "L10-012", "Mueller and Gorgels 2023": "L12-044",
    "Horvath 2026a": "L10-016", "Brecher 2011": "L11-085",
    # Part VI, chapter 18 (belt and chain variator; writer agent, checked by lane B)
    "Nakazawa 2023": "L03-010", "Nakazawa 2018": "L03-011", "van der Sluis 2013": "L03-007", "van der Sluis 2017": "L03-006",
    "Behrendt 2009": "L03-048", "Aladagli 2016": "L03-096", "Ichijo 2014": "L03-002", "Okuda 2017": "L03-009",
    "Narita 2012": "L03-113", "Narita 2014": "L03-053", "Iwai 2017": "L03-112", "Iwai 2023": "L03-111", "Omura 2019": "L03-116",
    "Ono 2019": "L03-114", "Uchidate 2024": "L03-110", "van Drogen 2004": "L03-119", "van der Laan 2004": "L03-118",
    "de Metsenaere 2004": "L03-104", "Ruan 2018": "L03-090",
    # Part VI, chapter 21 (power split; writer agent, checked by lane B)
    "Fu 2022": "L03-054",
    "Burress 2011": "L10-001", "Burress 2008": "L10-002", "Burress 2017": "L10-039", "Ayers 2013": "L10-006", "Staunton 2006": "L10-005",
    # Part IV, chapter 11 (converter)
    "Sayin and Schoeftner 2017": "L01-028", "Li and Sunden 2016": "L01-006", "Khafagy 2015": "L01-057",
    "Stuhldreher 2020": "L01-013", "Wu 2018": "L01-004", "Liu 2022": "L01-003", "Ran 2021": "L01-030",
    "Guo 2021": "L01-039", "Wang 2024": "L01-033", "Ran 2022a": "L01-034", "Ran 2022b": "L01-052",
    "Guo 2022": "L01-051", "Zhang 2023": "L01-053", "Liu 2023": "L01-048", "Kunisaki 2020": "L01-019",
    "SAE AE-29 contents": "L04-063",
    # Part IV, chapters 12 and 14 (writer drafts, merged by lane B)
    "Ejiri 2017": "L01-017", "Zhao 2018": "L01-027", "Rosbi 2014": "L01-018", "Rosbi 2015": "L01-016", "Qu 2022": "L01-049", "Takino 2018": "L01-029", "Ryu 2021": "L01-025", "Di 2019": "L02-043", "Thornton 2013": "L01-056", "Lin 2024": "L01-040", "Lobsinger 2021": "L01-041", "Huang 2021": "L01-043", "Dziubak 2023": "L01-044", "Zhang 2020": "L01-036", "Zhang and Liu 2022": "L01-045", "Kim 2024": "L01-050", "Cvok 2023": "L01-055", "Bond graph 2022": "L01-032", "EPA 2015a": "L01-009", "EPA 2015b": "L01-010", "EPA 2016": "L01-011",
    # Part IV, chapter 13
    "Liao 2006": "L01-002", "Cazangi and Martins 2007": "L01-001", "Xue and Li 2023": "L01-037", "Cukic 2026": "L01-035", "Schlegel 2009": "L01-026",
    "Honda 6MT 2006": "L05-016", "Arslan and Sagirli 2018": "L06-065", "Dylla 2010": "L06-070",
    "Ninarello 2020": "L11-090", "Singh and Sameer 2022": "L06-005", "Ryborz 2003": "L11-042",
    "Stockmeier 2008": "L11-043", "Novak 2010": "L11-045", "Bortoluzzi 2026": "L11-092", "Bedmar 2013": "L06-001",
    "Wazir 2013": "L06-004", "Medleri Hire Math 2018": "L02-007", "Zhang 2022": "L05-001", "Kawai 1996": "L06-035",
    "Farokhi Nejad 2019": "L06-062", "Farokhi Nejad and Chiandussi 2017": "L06-063", "Irfan 2018": "L05-003",
    "Li 2019": "L05-030", "Gopinath and Mayuram": "L09-073", "Bergqvist and Abrahamsson 2022": "L06-051",
    "Bourgois 2016": "L06-008", "Faidh-Allah 2018": "L06-013", "Rupnar 2016": "L06-012", "Kulkarni 2021": "L06-014",
    "Della Gatta 2018": "L06-076", "Li 2018": "L06-077", "Tentarelli 2023": "L09-063", "Pica": "L02-040",
    "Reinholds and Andreasson 2013": "L06-069", "Jacobson and Spickenreuter 2003": "L06-006", "Wramner 2018": "L06-072",
    "Chen 2019": "L04-049", "Kim 2016 patent": "L06-050", "Galvagno 2011": "L06-059", "Donatelli 2021": "L06-060",
    "Sherza 2022": "L06-066", "Shangguan 2018": "L06-075", "Wramner licentiate 2018": "L06-007",
    # Part X (lane B, round 10)
    "Weidler 2005": "L11-009", "Cameron and Krantz 2022": "L11-015", "CRGRAPH success run": "L11-001", "MIL-STD-1629A": "L11-026",
    "Dazer 2019": "L11-011", "Kissling 2022": "L11-016", "FEV ICCT 2013": "L12-026", "EPA Trends 2025": "L12-012",
}
def esc(s): return s.replace("\\", "").replace("&", r"\&").replace("%", r"\%").replace("#", r"\#").replace("_", r"\_")
rows = list(csv.DictReader(open(here / "citemap.csv", encoding="utf8")))
out = ["% generated by tools/build_citations.py from tools/citemap.csv -- do not edit by hand"]
seen = set()
for r in rows:
    if r["id"] in ("UNRESOLVED", "INTERNAL", "STD") or r["label"] in seen: continue
    seen.add(r["label"]); out.append(f"\\defsrc{{{esc(r['label'])}}}{{{r['id']}}}")
for k, v in ALIASES.items():
    if k in seen:  # BACKLOG 83(1): lane C added some aliases to citemap.csv as well; one definition each
        ids = {r["id"] for r in rows if r["label"] == k}
        if ids != {v}: print("alias/citemap mismatch:", k, v, ids)
        continue
    seen.add(k); out.append(f"\\defsrc{{{esc(k)}}}{{{v}}}")
(here.parent / "citations.tex").write_text("\n".join(out) + "\n", encoding="utf8")
print(len(out) - 1, "labels written;", sum(r['id'] == 'UNRESOLVED' for r in rows), "unresolved left undefined")
