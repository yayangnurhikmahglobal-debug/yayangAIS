import streamlit as st
import networkx as nx
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches

# ── Data Kampus ───────────────────────────────────────────────
EDGES = [
    ("Gerbang",   "Parkiran",     50),
    ("Parkiran",  "Gedung A",     30),
    ("Parkiran",  "Kantin",       40),
    ("Gedung A",  "Gedung B",     20),
    ("Gedung A",  "Lab",          35),
    ("Gedung B",  "Perpustakaan", 25),
    ("Gedung B",  "Akademik",     30),
    ("Akademik",  "TU",           15),
    ("Akademik",  "Finance",      20),
    ("Kantin",    "Mushola",      40),
    ("Kantin",    "Lapangan",     50),
    ("Lapangan",  "Mushola",      30),
]

POS = {
    "Gerbang":      (0, 2),
    "Parkiran":     (1, 2),
    "Gedung A":     (2, 3),
    "Gedung B":     (3, 3),
    "Lab":          (2, 4),
    "Perpustakaan": (4, 3),
    "Akademik":     (3, 2),
    "TU":           (4, 2),
    "Finance":      (4, 1),
    "Kantin":       (1, 1),
    "Mushola":      (2, 0),
    "Lapangan":     (1, 0),
}

# ── Build Graph ───────────────────────────────────────────────
G = nx.Graph()
for u, v, w in EDGES:
    G.add_edge(u, v, weight=w)

# ── Visualisasi ───────────────────────────────────────────────
def gambar_peta(path=None):
    fig, ax = plt.subplots(figsize=(10, 6))
    fig.patch.set_facecolor("#f0f4f8")
    ax.set_facecolor("#f0f4f8")

    path_edges = set(zip(path, path[1:])) | set(zip(path[1:], path)) if path else set()

    edge_colors = ["#e74c3c" if (u,v) in path_edges or (v,u) in path_edges
                   else "#b0bec5" for u, v in G.edges()]
    edge_widths = [4 if (u,v) in path_edges or (v,u) in path_edges
                   else 1.5 for u, v in G.edges()]

    node_colors = []
    for node in G.nodes():
        if path and node == path[0]:   node_colors.append("#2ecc71")
        elif path and node == path[-1]: node_colors.append("#e74c3c")
        elif path and node in path:    node_colors.append("#f39c12")
        else:                          node_colors.append("#3498db")

    nx.draw(G, POS, ax=ax, with_labels=True, node_color=node_colors,
            edge_color=edge_colors, width=edge_widths,
            node_size=1200, font_size=7.5, font_weight="bold")

    labels = {k: f"{v}m" for k, v in nx.get_edge_attributes(G, "weight").items()}
    nx.draw_networkx_edge_labels(G, POS, edge_labels=labels, ax=ax, font_size=7)

    legend = [
        mpatches.Patch(color="#2ecc71", label="Asal"),
        mpatches.Patch(color="#e74c3c", label="Tujuan"),
        mpatches.Patch(color="#f39c12", label="Rute"),
        mpatches.Patch(color="#3498db", label="Area lain"),
    ]
    ax.legend(handles=legend, loc="lower right", fontsize=8)
    ax.set_title("🏫 Campus Glo Navigator", fontsize=13, fontweight="bold", pad=12)
    return fig

# ── Streamlit UI ──────────────────────────────────────────────
st.set_page_config(page_title="Campus Glo Navigator", page_icon="🏫", layout="centered")
st.title("🏫 Campus Glo Navigator")
st.caption("Cari rute tercepat antar area kampus menggunakan algoritma Dijkstra")

nodes = sorted(G.nodes())
col1, col2 = st.columns(2)
with col1:
    asal   = st.selectbox("📍 Dari", nodes, index=nodes.index("Gerbang"))
with col2:
    tujuan = st.selectbox("🎯 Ke",   nodes, index=nodes.index("Kantin"))

if st.button("🔍 Cari Rute", use_container_width=True):
    if asal == tujuan:
        st.warning("Asal dan tujuan sama!")
    else:
        path  = nx.dijkstra_path(G, asal, tujuan, weight="weight")
        jarak = nx.dijkstra_path_length(G, asal, tujuan, weight="weight")
        st.success(f"**Rute:** {' → '.join(path)}")
        c1, c2 = st.columns(2)
        c1.metric("📏 Total Jarak", f"{jarak} meter")
        c2.metric("🚶 Estimasi Waktu", f"{round(jarak / 50)} menit")
        st.pyplot(gambar_peta(path))
else:
    st.pyplot(gambar_peta())

with st.expander("📊 Info Graph"):
    st.write(f"**Total area (node):** {G.number_of_nodes()}")
    st.write(f"**Total jalur (edge):** {G.number_of_edges()}")
    for u, v, d in G.edges(data=True):
        st.write(f"- {u} ↔ {v} : {d['weight']} meter")
