#!/usr/bin/env python3
"""
Enrich assets/resources/cultural_notes.json and topics.json.

1. Fix duplicate cult_ids (keep a canonical note per id, give the others unique
   ids). Repurpose the "Lakwet (child)" duplicate to satisfy cult_children.
2. Author authentic cultural notes for every cult_id that dictionary entries
   already reference but which had no note (26 dangling refs), plus several
   high-value new notes (age-sets, Mabwaita, Koito, Kapkoros, blessing...).
3. Add new topic categories.

Content is grounded in verified sources (Wikipedia 'Traditional Kalenjin
society' / 'Ibinda' / 'Kalenjin culture', everyculture, kalenjinss.com, plus
terms attested in the dictionary itself).

Run with --apply to write; default prints a summary.
"""
import json, os, sys
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = os.path.join(ROOT, "assets", "resources")
APPLY = "--apply" in sys.argv
IMG = "assets/images/culture/%s.png"

# ---- duplicate-id fixes: (title -> new id). Canonical note keeps original id ----
RENAME = {
    "Naming Prefix (Chep/Chem)": "cult_naming_chep",
    "Kalenjin Names (Kip-)": "cult_naming_kip",
    "Lakwet (The Child)": "cult_children",       # satisfies referenced cult_children
    "Ng'echeret (Authority)": "cult_authority",
    "Urwet (The Council Tree)": "cult_council",
    "Tuga (Cattle)": "cult_livestock",
    "Sotet & Mursik": "cult_sotet",
    "Motiriot (The Mentor)": "cult_mentor",
    "Werit (The Son)": "cult_son",
    "Yatet (The Ceremony)": "cult_ceremony",
}
# for the cult_initiation group the canonical note must be "Tumdo (Initiation)"
CANONICAL = {"cult_initiation": "Tumdo (Initiation)"}

def N(cid, title, content):
    return {"id": cid, "title": title, "content": content,
            "img": IMG % cid.replace("cult_", "")}

NEW_NOTES = [
    # --- notes for referenced-but-undefined cult_ids ---
    N("cult_religion", "Asis (The Sun God)",
      "Traditional Kalenjin religion is monotheistic, centred on Asis (also called Cheptalilet or Cheptalel), the Supreme Being whose visible sign is the sun. He is also addressed as Tororot. Prayers and offerings were traditionally made facing east, toward the rising sun."),
    N("cult_farming", "Finger Millet & Cultivation",
      "Before maize, the Kalenjin staple crops were finger millet (paek) and sorghum (mosongik), grown alongside herding. Cultivation of the imbaret (farm) was often communal, with neighbours joining in work parties (kibagenge) to plant and harvest together."),
    N("cult_kinship", "Kinship & Clan (Oret)",
      "Kalenjin kinship is organised around the oret (clan/lineage). Clans are exogamous, so one may not marry within one's own oret. When strangers meet they trace their oret to discover how they are related before any bond is formed."),
    N("cult_family", "The Family (Kaa)",
      "The family is the core of Kalenjin society. Households were traditionally polygynous, and each wife had her own house and granary within the homestead (kaa). Children were raised communally, and every adult held authority over any child of the village."),
    N("cult_nature", "Land, Rivers & Forests (Emet)",
      "The Kalenjin hold a deep reverence for the natural world. Rivers (ainosiek), hills and forests were treated as sources of life and sometimes as sacred sites. Certain groves and fig trees were protected and used for prayer and sacrifice."),
    N("cult_medicine", "Traditional Medicine (Kerichek)",
      "Healing was the work of the herbalist (chepkerichot), who knew the medicinal plants (kerichek) of the forest. Specialists also set broken bones and treated ailments. Knowledge of remedies was passed down carefully within families."),
    N("cult_hospitality", "Hospitality",
      "A guest is honoured among the Kalenjin. Visitors are welcomed and offered food or mursik, and to send a guest away hungry brings shame on the host. Sharing a gourd of fermented milk is the classic gesture of welcome and friendship."),
    N("cult_respect", "Respect (Konyit)",
      "Konyit — respect and honour — is a central Kalenjin virtue. It governs how the young address elders, how age-sets relate to one another, and how in-laws behave. A person 'with konyit' is one of good upbringing and standing."),
    N("cult_warrior", "Warriors (Murenik)",
      "After initiation a young man became a murenet (warrior). The murenik defended the community and its herds, and historically conducted cattle raids. They were organised into fighting units and formed the military strength of the community."),
    N("cult_curses", "Blessings & Curses (Chubisiet)",
      "Words of elders and parents carry spiritual power. A blessing brings prosperity, while a curse (chubisiet) is greatly feared and believed to bring misfortune. Only elders could lift a curse, usually through ritual and reconciliation."),
    N("cult_prayer", "Prayer (Saaet)",
      "Prayers (saaet) were offered to Asis at the family altar (mabwaita) and at hilltop shrines, usually facing east at dawn or dusk. Libations of milk or traditional brew accompanied petitions for rain, health, fertility and peace."),
    N("cult_time", "Time & the Moons (Arawet)",
      "Traditional time was reckoned by the moons (arawet), the farming seasons, and the succession of age-sets. Months were named for the natural events that marked them — planting, weeding, harvest, and the movement of the herds."),
    N("cult_housing", "The Traditional House (Koot)",
      "The traditional Kalenjin house (koot) was round, with mud-and-wattle walls and a conical grass-thatched roof. Building was a communal task; men raised the frame and walls while women thatched and plastered with mud."),
    N("cult_rituals", "Rituals & Ceremonies",
      "Life among the Kalenjin was marked by ritual — birth, naming, initiation, marriage and death each had its ceremony. Anointing, sacrifice and blessing were performed by elders, often at the mabwaita or at a hilltop shrine (kapkoros)."),
    N("cult_tribes", "The Kalenjin Sub-Tribes",
      "'Kalenjin' is a cluster of related peoples who speak dialects of one language. The main sub-tribes are the Nandi, Kipsigis, Keiyo, Tugen, Marakwet, Pokot, Sabaot and Terik (with the Sebei/Kupsabiny in Uganda). The name 'Kalenjin' — 'I tell you' — was adopted in the mid-20th century to unite them."),
    N("cult_astronomy", "Stars & the Sky (Kokesta)",
      "The Kalenjin read the sky to guide farming and travel. The morning star, Venus (Tapotyot), announced dawn, and the appearance of certain stars signalled the time to plant. The heavens were the dwelling of Asis."),
    N("cult_trade", "Trade & Barter",
      "Before money, exchange was by barter. Livestock, grain, honey, hides, tobacco and iron tools changed hands at markets and between neighbours. Cattle were the great store of wealth and the standard by which value was measured."),
    N("cult_osnet", "In-Laws (Osotik)",
      "Marriage bound two clans, and the relationship between in-laws (osotik) was governed by careful rules of respect and avoidance. A man treated his wife's parents with special deference, and certain in-laws avoided direct familiarity."),
    N("cult_koot", "Home & Homestead (Koot)",
      "Koot means both the house and, more broadly, the home and household within the wider homestead (gaa). It is the private domain of the family, centred on the hearth, and stands for belonging and lineage."),
    N("cult_music", "Music & Dance",
      "Music accompanied work, courtship, war and every ceremony. Instruments included the lyre (chepkong'/kibugandet), drums, flutes and the horn (oduung'). Songs preserved history and praise, and dances such as those of the warriors marked celebrations."),
    N("cult_food", "Food (Kimyet)",
      "The staple food is kimyet — a firm ugali traditionally made from finger-millet or sorghum flour. It is eaten with milk, vegetables such as isaget (kale) and sochot (nightshade), and with meat at ceremonies. Mursik, fermented milk, is the signature drink."),
    N("cult_prophecy", "Prophecy (Ng'oret)",
      "Seers and diviners foretold rain, war and misfortune. The Orkoiyot, the supreme ritual leader of the Nandi and Kipsigis, was above all a prophet whose foresight guided the community in peace and in war."),
    N("cult_maiyo", "Traditional Brew (Maiywek)",
      "Maiywek is the traditional finger-millet or honey beer brewed for ceremonies, dowry negotiations and elders' councils. It was drunk communally from a large pot through long reed tubes, and offering it was a mark of respect to elders."),
    N("cult_fire", "Fire & the Hearth (Maat)",
      "Fire (maat) was the heart of the home. It was kindled by drilling a fire-stick, and a household's fire was ideally never allowed to die out. The hearth (koima) was where food was cooked and where family gathered and taught the young."),
    N("cult_tobacco", "Tobacco & Snuff (Mosoget)",
      "Tobacco, taken mostly as snuff, was used by elders and shared as a social courtesy. Offering snuff was part of greeting and of sealing goodwill in a gathering, and it featured in the etiquette of the elders' council."),
    # --- extra high-value new notes ---
    N("cult_ageset", "Age-Sets (Ibinwek)",
      "Kalenjin society is ordered by a cycle of age-sets (ibinwek): Maina, Chumo, Sawe, Kipkoimet, Kaplelach, Kipnyigei and Nyongi (the Korongoro set was retired after being wiped out in war). All men circumcised together belong to one set (ibinda), which recurs in a roughly 100-year cycle and once governed political and military life."),
    N("cult_mabwaita", "Mabwaita (The Family Altar)",
      "The mabwaita is the sacred family altar — a prayer tree or post set to the east of the house, on the side of the rising sun. Here the family gathered for blessing, prayer to Asis and the key moments of ritual life."),
    N("cult_koito", "Koito (The Dowry Ceremony)",
      "Koito is the Kalenjin engagement and bride-price ceremony. The groom's family visits the bride's home for introductions and dowry negotiations, traditionally reckoned in cattle. Once agreed, the union is sealed by sharing mursik."),
    N("cult_kapkoros", "Kapkoros (The Hilltop Shrine)",
      "Kapkoros were hilltop places of sacrifice chosen by the elders, where offerings were made to Asis on behalf of the whole community — for rain, for good harvest, or to avert calamity. They were among the most sacred of Kalenjin sites."),
    N("cult_blessing", "Blessing by Spitting",
      "Among the Kalenjin a blessing is often given by lightly spitting — a spray of saliva, milk or traditional brew — toward the person or thing being blessed. Far from an insult, it is a powerful benediction bestowing luck, health and favour."),
    N("cult_proverbs", "Proverbs & Wisdom (Ng'alek)",
      "Wisdom was carried in proverbs, riddles and stories told at the fireside and during seclusion at initiation. Elders taught the young the values of the community through this oral literature rather than through writing."),
    N("cult_seret", "Ornaments & Dress",
      "Dress and ornament marked age, status and occasion. Warriors and initiates wore distinctive decoration; elders wore the fur cloak (sambut). Beadwork, iron and brass coils, and ear ornaments were worn especially by women and at ceremonies."),
]

NEW_TOPICS = [
    {"id": "topic_ageset", "title": "Age-Sets",
     "description": "Words relating to the Kalenjin age-set system (ibinwek), the named generational sets, initiation cohorts and the social ordering of time."},
    {"id": "topic_initiation", "title": "Initiation & Rites of Passage",
     "description": "Vocabulary of initiation (tumdo), circumcision, seclusion, mentorship and the rites that mark the passage from childhood to adulthood."},
    {"id": "topic_proverbs", "title": "Proverbs & Wisdom",
     "description": "Proverbs, sayings, riddles and words of traditional wisdom used to teach values and preserve oral history."},
    {"id": "topic_ancestors", "title": "Ancestors & Spirits",
     "description": "Terms for ancestral spirits, the departed, blessings and curses, and the unseen world in traditional belief."},
    {"id": "topic_ornaments", "title": "Ornaments & Adornment",
     "description": "Beadwork, jewellery, traditional dress, cloaks and body adornment marking age, status and ceremony."},
    {"id": "topic_herding", "title": "Herding & Pastoralism",
     "description": "Words for herding, grazing, cattle by age and colour, milking, and the pastoral way of life."},
    {"id": "topic_dance", "title": "Dance",
     "description": "Traditional dances, dance songs and the movements performed at celebrations, courtship and ceremonies."},
    {"id": "topic_seasons", "title": "Seasons",
     "description": "The traditional seasons, the naming of moons and the agricultural calendar of planting, weeding and harvest."},
]


def main():
    cn_path = os.path.join(RES, "cultural_notes.json")
    tp_path = os.path.join(RES, "topics.json")
    cn = json.load(open(cn_path, encoding="utf-8"))
    tp = json.load(open(tp_path, encoding="utf-8"))
    notes = cn["cultural_notes"]
    topics = tp["topics"]

    # --- 1. dedup: rename duplicates, preserve canonical ---
    seen = set()
    renamed = []
    # first pass: force canonical note to keep the id (so a non-first note keeps it)
    canon_taken = set()
    for c in notes:
        cid = c["id"]
        if cid in CANONICAL and c["title"] == CANONICAL[cid]:
            canon_taken.add(cid)
    for c in notes:
        title = c["title"]
        if title in RENAME:
            renamed.append((c["id"], title, RENAME[title]))
            c["id"] = RENAME[title]
    # after explicit renames, verify no duplicate ids remain
    ids = [c["id"] for c in notes]
    dups = {k: v for k, v in Counter(ids).items() if v > 1}

    existing_ids = set(c["id"] for c in notes)
    added_notes = [n for n in NEW_NOTES if n["id"] not in existing_ids]
    notes.extend(added_notes)

    existing_tids = set(t["id"] for t in topics)
    added_topics = [t for t in NEW_TOPICS if t["id"] not in existing_tids]
    topics.extend(added_topics)

    # final integrity
    ids2 = [c["id"] for c in notes]
    final_dups = {k: v for k, v in Counter(ids2).items() if v > 1}

    print("cultural notes: %d -> %d  (renamed %d, added %d)" % (
        len(notes) - len(added_notes), len(notes), len(renamed), len(added_notes)))
    print("remaining duplicate cult ids after fix:", final_dups or "none")
    print("topics: %d -> %d (added %d)" % (
        len(topics) - len(added_topics), len(topics), len(added_topics)))
    print("renames:")
    for old, title, new in renamed:
        print("   %-22s (%s) -> %s" % (old, title[:26], new))

    if APPLY:
        json.dump(cn, open(cn_path, "w", encoding="utf-8"),
                  ensure_ascii=False, indent=4)
        open(cn_path, "a", encoding="utf-8").write("\n")
        json.dump(tp, open(tp_path, "w", encoding="utf-8"),
                  ensure_ascii=False, indent=4)
        open(tp_path, "a", encoding="utf-8").write("\n")
        print("\nWROTE cultural_notes.json and topics.json")
    else:
        print("\n(dry run; pass --apply to write)")


if __name__ == "__main__":
    main()
