#!/usr/bin/env python3
"""
AziNews Horoscop Generator

Fiecare zodie primește zilnic o frază principală și un sfat scurt. Alegerea depinde doar de dată:
- aceeași zodie nu revede fraza principală timp de 60 de zile, iar perechea frază + sfat 1860 de zile;
- în aceeași zi, două zodii nu primesc niciodată aceeași frază sau același sfat.
"""
import json
import sys
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

RO_TZ = ZoneInfo("Europe/Bucharest")
OUT = Path(__file__).parent / "data" / "horoscope.json"

SIGNS = ["Berbec", "Taur", "Gemeni", "Rac", "Leu", "Fecioară",
         "Balanță", "Scorpion", "Săgetător", "Capricorn", "Vărsător", "Pești"]

# Temele alternează (muncă, relații, bani, stare de bine, planuri), ca zilele la rând să nu semene.
MAIN = [
    "La muncă, o idee de-a ta prinde contur.",
    "Cineva apropiat are nevoie să fie ascultat.",
    "O cheltuială amânată revine în discuție.",
    "Corpul îți cere o pauză adevărată.",
    "Un plan vechi merită o a doua șansă.",
    "O sarcină grea se dovedește mai simplă decât părea.",
    "Un mesaj neașteptat îți înseninează ziua.",
    "E o zi bună să îți pui ordine în bani.",
    "Energia revine spre seară.",
    "O schimbare de program îți deschide o ușă.",
    "Colegii contează pe răbdarea ta.",
    "O discuție sinceră limpezește o neînțelegere.",
    "O ofertă tentantă cere o verificare atentă.",
    "Aerul curat îți face mai bine decât crezi.",
    "Curiozitatea te duce într-un loc interesant.",
    "Termini ceva ce trenează de săptămâni bune.",
    "Un prieten vechi dă un semn de viață.",
    "Un calcul refăcut îți aduce o surpriză plăcută.",
    "Somnul bun de aseară se simte în tot ce faci.",
    "O decizie mică schimbă ritmul săptămânii.",
    "Cineva observă efortul pe care îl depui.",
    "Familia îți cere părerea într-o chestiune importantă.",
    "Micile economii încep să se vadă.",
    "Gândurile se așază dacă încetinești puțin.",
    "O invitație te scoate din rutină.",
    "O întrebare bună valorează azi cât un răspuns.",
    "Un gest mic apropie pe cineva de tine.",
    "Nu e ziua potrivită pentru cumpărături din impuls.",
    "O plimbare scurtă îți schimbă starea.",
    "Un drum scurt aduce o întâlnire utilă.",
    "Ai de ales între rapid și bine făcut.",
    "O glumă bună destinde atmosfera acasă.",
    "O factură sau un contract merită recitite.",
    "Muzica potrivită îți ridică moralul.",
    "Un proiect personal cere un prim pas.",
    "O critică primită azi ascunde un sfat bun.",
    "O persoană nouă îți stârnește interesul.",
    "Primești o informație utilă despre bani.",
    "Ai mai multă răbdare decât de obicei.",
    "Un detaliu ignorat până acum devine important.",
    "Lucrul în echipă merge mai bine decât de unul singur.",
    "O amintire frumoasă îți aduce zâmbetul pe buze.",
    "Un obiect pierdut ar putea ieși la iveală.",
    "O masă tihnită îți face bine azi.",
    "O schimbare în casă îți dă un aer nou.",
    "Ziua cere concentrare în prima parte.",
    "O împăcare e mai aproape decât pare.",
    "O promisiune mai veche își arată roadele.",
    "Liniștea de seară îți limpezește mintea.",
    "O idee spontană merită notată.",
    "Un răspuns așteptat de mult se apropie.",
    "Cineva îți întoarce o favoare.",
    "Bugetul respiră dacă renunți la un moft.",
    "Un hobby lăsat deoparte te cheamă înapoi.",
    "Înveți ceva util dintr-o greșeală măruntă.",
    "O ședință sau o discuție se încheie în favoarea ta.",
    "Cei dragi îți simt prezența mai mult ca oricând.",
    "O alegere chibzuită te scutește de o cheltuială.",
    "Mișcarea, oricât de puțină, îți prinde bine.",
    "Un vis îndrăzneț începe să pară posibil.",
]

ADVICE = [
    "Ia lucrurile pe rând.",
    "Spune ce gândești, dar cu blândețe.",
    "Nu te grăbi cu răspunsul.",
    "Ai încredere în instinct.",
    "Lasă telefonul deoparte o oră.",
    "Cere ajutor dacă ai nevoie.",
    "Notează-ți ideile.",
    "Fă loc și pentru odihnă.",
    "Începe cu ce e mai greu.",
    "Zâmbește, contează.",
    "Verifică de două ori detaliile.",
    "Păstrează-ți calmul.",
    "Sună pe cineva drag.",
    "Lasă trecutul în urmă.",
    "Încearcă ceva nou.",
    "Ascultă mai mult decât vorbești.",
    "Bucură-te de lucrurile simple.",
    "Pune limite clare.",
    "Nu promite prea mult.",
    "Mulțumește cuiva azi.",
    "Lasă programul mai liber.",
    "Mergi până la capăt.",
    "Nu lua totul personal.",
    "Alege calea simplă.",
    "Fă un pas mic, dar sigur.",
    "Lasă loc surprizelor.",
    "Respiră adânc înainte să decizi.",
    "Oferă fără să aștepți ceva.",
    "Rămâi la planul tău.",
    "Privește partea bună.",
    "Ai grijă de tine.",
]


def get_daily_horoscope(day=None):
    """Horoscopul pentru o zi (implicit azi, ora României)."""
    n = (day or datetime.now(RO_TZ).date()).toordinal()
    return [{"sign": s,
             "msg": f"{MAIN[(n + i * 7) % len(MAIN)]} {ADVICE[(n * 7 + i * 3) % len(ADVICE)]}"}
            for i, s in enumerate(SIGNS)]


def main():
    today = datetime.now(RO_TZ).date()
    # --if-new-day: rulează doar dacă horoscopul nu e deja de azi (folosit de actualizarea orară)
    if "--if-new-day" in sys.argv:
        try:
            if json.loads(OUT.read_text(encoding="utf-8")).get("date") == today.isoformat():
                print("Horoscopul e deja de azi.")
                return
        except (OSError, ValueError):
            pass
    items = get_daily_horoscope(today)
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(json.dumps({"date": today.isoformat(), "items": items},
                              ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"Horoscop actualizat pentru {today}")
    for h in items:
        print(f"  {h['sign']}: {h['msg']}")


if __name__ == "__main__":
    main()
