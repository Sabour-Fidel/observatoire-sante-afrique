import streamlit as st

from obs_sante import analysis
from obs_sante.config import COUNTRIES, INDICATORS, SOURCE_NOTE
from obs_sante.dashboard import load_metadata, require_data

st.set_page_config(page_title="lamana", page_icon="🩺", layout="wide")

# (fichier, titre, icône, thèmes affichés sur la page, description)
PAGES = [
    ("pages/1_Paludisme.py", "Paludisme", "🦟", {"Paludisme"},
     "Incidence et décès estimés"),
    ("pages/2_Vaccination.py", "Vaccination", "💉", {"Vaccination", "Maladies évitables"},
     "Couverture vaccinale et cas de maladies évitables"),
    ("pages/3_Mortalite.py", "Mortalité", "👶", {"Mortalité", "Contexte"},
     "Mortalité maternelle, infantile, néonatale et espérance de vie"),
    ("pages/5_Violence_et_catastrophes.py", "Violence et catastrophes", "🛡️",
     {"Violence", "Catastrophes"},
     "Homicides, violence envers les enfants, catastrophes naturelles"),
    ("pages/6_Sante_mentale.py", "Santé mentale", "🧠", {"Santé mentale"},
     "Suicide, dépression et ressources en santé mentale"),
    ("pages/7_Comparaison.py", "Comparaison", "⚖️", None,
     "Comparer des pays sur tous les indicateurs"),
]

df = require_data()
meta = load_metadata()

st.title("lamana")
# Identité visuelle et présentation
st.markdown(
    """
    <div style="padding: 10px 0 15px 0;">
        <h2 style="color: #52677F; font-weight: 400; margin-top: 5px;">
            🩺 Observatoire des données de santé publique
        </h2>
    </div>
    """,
    unsafe_allow_html=True
)

st.markdown(
    f"Suivi de **{len(INDICATORS)} indicateurs** de santé publique dans les "
    f"**{len(COUNTRIES)} pays d'Afrique subsaharienne francophone**, à partir des données "
    "ouvertes de l'OMS : paludisme, vaccination, mortalité, violence, catastrophes naturelles "
    "et santé mentale."
)

c1, c2, c3, c4 = st.columns(4)
c1.metric("Pays", df["iso3"].nunique())
c2.metric("Indicateurs", df["indicateur"].nunique())
c3.metric("Période", f"{df['annee'].min()}–{df['annee'].max()}")
c4.metric("Mise à jour", meta.get("mise_a_jour", "—")[:10])

# --- Navigation par thème --------------------------------------------------------------
st.subheader("Explorer par thème")
cols = st.columns(3)
for i, (fichier, titre, icone, themes, description) in enumerate(PAGES):
    n = len(INDICATORS) if themes is None else sum(
        1 for m in INDICATORS.values() if m["theme"] in themes)
    with cols[i % 3].container(border=True):
        st.page_link(fichier, label=f"**{titre}**", icon=icone)
        st.caption(f"{description} · {n} indicateur{'s' if n > 1 else ''}")

# --- Repères ----------------------------------------------------------------------------
U5 = "MDG_0000000007"
u5 = df[df["indicateur"] == U5]
if not u5.empty:
    debut, fin = 2000, int(u5["annee"].max())
    evo = analysis.evolution(df, U5, debut, fin)
    if not evo.empty:
        st.subheader(f"Repère : mortalité des moins de 5 ans, {debut}–{fin}")
        r1, r2, r3 = st.columns(3)
        r1.metric("Variation médiane", f"{evo['variation_pct'].median():+.0f} %")
        meilleur = evo.iloc[0]
        r2.metric("Plus forte baisse", meilleur["pays"], f"{meilleur['variation_pct']:+.0f} %",
                  delta_color="inverse")
        pire = analysis.latest(df, U5).iloc[0]
        r3.metric("Taux le plus élevé", pire["pays"],
                  f"{pire['valeur']:.0f} pour 1 000", delta_color="off")

# --- Vue d'ensemble ---------------------------------------------------------------------
st.subheader("Vue d'ensemble de tous les indicateurs")
themes_dispo = sorted({m["theme"] for m in INDICATORS.values()})
choix = st.multiselect("Filtrer par thème", themes_dispo, default=themes_dispo)

rows = []
for code, m in INDICATORS.items():
    if m["theme"] not in choix:
        continue
    d = df[df["indicateur"] == code]
    last = analysis.latest(df, code)
    if last.empty:
        continue
    meilleur = last.iloc[-1] if not m["higher_is_better"] else last.iloc[0]
    pire = last.iloc[0] if not m["higher_is_better"] else last.iloc[-1]
    a0, a1 = int(d["annee"].min()), int(d["annee"].max())
    rows.append({
        "Thème": m["theme"], "Indicateur": m["label"], "Unité": m["unit"],
        "Pays": d["iso3"].nunique(), "Période": str(a0) if a0 == a1 else f"{a0}–{a1}",
        "Médiane": round(last["valeur"].median(), 1),
        "Meilleur": f"{meilleur['pays']} ({meilleur['valeur']:.1f})",
        "Plus en difficulté": f"{pire['pays']} ({pire['valeur']:.1f})",
    })
st.dataframe(rows, hide_index=True, width="stretch")

with st.expander("Comment lire ces données"):
    st.markdown(
        "- Les valeurs « meilleur » et « plus en difficulté » portent sur la **dernière année "
        "disponible de chaque pays**, qui peut différer d'un pays à l'autre.\n"
        "- Beaucoup de chiffres sont des **estimations modélisées** par l'OMS, pas des "
        "comptages directs : les tendances sont plus fiables que les valeurs d'une seule année.\n"
        "- Les indicateurs issus d'**enquêtes** (santé mentale, violence envers les enfants) "
        "ont peu d'années disponibles et couvrent parfois moins de pays.\n"
        "- Sur les cartes, le **vert** signale qu'une valeur plus haute est favorable "
        "(couverture vaccinale), le **rouge** qu'une valeur plus haute est défavorable "
        "(mortalité).\n"
        "- Détails dans la méthodologie et le dictionnaire de données du dépôt (dossier `docs/`)."
    )
st.caption(SOURCE_NOTE)
