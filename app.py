import itertools
import math
import streamlit as st
import networkx as nx
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon
import pandas as pd

# ---------------------------------------------------------
# Page Configuration & Soft-Light Styling
# ---------------------------------------------------------
st.set_page_config(
    page_title="Applications of Graph Theory in Computer Networks",
    page_icon="📘",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    .stApp {
        background-color: #FFFFFF;
        color: #1E293B;
    }
    section[data-testid="stSidebar"] {
        background-color: #F8FAFC;
        border-right: 1px solid #E2E8F0;
    }
    .profile-card {
        background-color: #FFFFFF;
        border: 1px solid #CBD5E1;
        border-radius: 14px;
        padding: 24px 28px;
        margin-bottom: 20px;
        box-shadow: 0 1px 4px rgba(15, 23, 42, 0.04);
    }
    .avatar-circle {
        width: 78px;
        height: 78px;
        border-radius: 50%;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 1.65rem;
        font-weight: 700;
        color: #FFFFFF;
        margin-bottom: 14px;
        box-shadow: 0 3px 8px rgba(37, 99, 235, 0.22);
    }
    .concept-card {
        background-color: #F8FAFC;
        border: 1px solid #E2E8F0;
        border-left: 5px solid #2563EB;
        border-radius: 10px;
        padding: 16px 20px;
        margin-bottom: 16px;
    }
    .conclusion-box {
        background-color: #FFFFFF;
        border: 1px solid #CBD5E1;
        border-radius: 12px;
        padding: 20px 24px;
        margin-bottom: 22px;
        font-size: 1.02rem;
        line-height: 1.6;
        color: #1E293B;
    }
    .closing-hero {
        background-color: #F8FAFC;
        border: 1px solid #E2E8F0;
        border-radius: 14px;
        padding: 34px 24px;
        text-align: center;
        margin: 18px 0 22px 0;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ---------------------------------------------------------
# Java Island Inter-City Fiber & Highway Network Data
# ---------------------------------------------------------
JAVA_ISLAND_COASTLINE = [
    (105.35, -6.38),
    (105.85, -5.95),
    (106.85, -6.08),
    (107.80, -6.22),
    (108.58, -6.68),
    (109.65, -6.82),
    (110.45, -6.92),
    (110.85, -6.45),
    (111.65, -6.72),
    (112.75, -7.15),
    (113.30, -7.65),
    (114.42, -7.75),
    (114.48, -8.45),
    (113.55, -8.40),
    (112.60, -8.35),
    (111.45, -8.25),
    (110.35, -8.02),
    (109.10, -7.78),
    (107.75, -7.55),
    (106.45, -7.35),
    (105.55, -6.85),
]

JAVA_CITIES = {
    "Serang": (106.15, -6.12),
    "Jakarta": (106.85, -6.20),
    "Bogor": (106.80, -6.60),
    "Bandung": (107.61, -6.91),
    "Cirebon": (108.55, -6.73),
    "Purwokerto": (109.24, -7.42),
    "Semarang": (110.42, -6.97),
    "Yogyakarta": (110.37, -7.80),
    "Surakarta": (110.82, -7.57),
    "Madiun": (111.52, -7.63),
    "Surabaya": (112.75, -7.25),
    "Malang": (112.63, -7.98),
    "Banyuwangi": (114.37, -8.22),
}

# Edges: (City A, City B, Distance in km)
JAVA_LINKS = [
    ("Serang", "Jakarta", 90),
    ("Jakarta", "Bogor", 55),
    ("Jakarta", "Cirebon", 220),
    ("Bogor", "Bandung", 125),
    ("Bandung", "Cirebon", 130),
    ("Bandung", "Purwokerto", 245),
    ("Cirebon", "Semarang", 235),
    ("Cirebon", "Purwokerto", 145),
    ("Purwokerto", "Yogyakarta", 165),
    ("Semarang", "Yogyakarta", 120),
    ("Semarang", "Surakarta", 105),
    ("Yogyakarta", "Surakarta", 65),
    ("Surakarta", "Madiun", 110),
    ("Semarang", "Surabaya", 350),
    ("Madiun", "Surabaya", 165),
    ("Madiun", "Malang", 185),
    ("Surabaya", "Malang", 90),
    ("Surabaya", "Banyuwangi", 290),
    ("Malang", "Banyuwangi", 255),
]

# ---------------------------------------------------------
# Campus & Regional Network Topologies Dataset
# ---------------------------------------------------------
NETWORK_SCENARIOS = {
    "University Campus Backbone (8 Nodes)": {
        "description": "Fiber-optic campus backbone connecting core routers, faculty buildings, and servers. Edge weights represent link latency (ms).",
        "nodes": {
            "Core-Router": (0.0, 0.52),
            "Server-Room": (-0.62, 0.88),
            "Library": (0.62, 0.88),
            "Eng-Building": (-0.90, 0.18),
            "Science-Lab": (0.0, 0.0),
            "Admin-Hall": (0.90, 0.18),
            "Student-Dorm": (-0.52, -0.62),
            "Auditorium": (0.52, -0.62),
        },
        "edges": [
            ("Core-Router", "Server-Room", 4),
            ("Core-Router", "Library", 6),
            ("Core-Router", "Science-Lab", 3),
            ("Server-Room", "Eng-Building", 5),
            ("Library", "Admin-Hall", 4),
            ("Eng-Building", "Science-Lab", 7),
            ("Science-Lab", "Admin-Hall", 5),
            ("Eng-Building", "Student-Dorm", 6),
            ("Science-Lab", "Student-Dorm", 8),
            ("Science-Lab", "Auditorium", 6),
            ("Admin-Hall", "Auditorium", 5),
            ("Student-Dorm", "Auditorium", 4),
        ],
    },
    "Enterprise Regional ISP Mesh (7 Nodes)": {
        "description": "High-redundancy regional ISP topology with alternate fiber paths between edge gateways and cloud data centers.",
        "nodes": {
            "Gateway-A": (-0.88, 0.42),
            "Gateway-B": (-0.88, -0.42),
            "Switch-1": (-0.28, 0.62),
            "Switch-2": (-0.28, -0.62),
            "Core-ISP": (0.22, 0.0),
            "Cloud-East": (0.86, 0.48),
            "Cloud-West": (0.86, -0.48),
        },
        "edges": [
            ("Gateway-A", "Switch-1", 3),
            ("Gateway-A", "Switch-2", 8),
            ("Gateway-B", "Switch-2", 2),
            ("Gateway-B", "Switch-1", 7),
            ("Switch-1", "Core-ISP", 4),
            ("Switch-2", "Core-ISP", 3),
            ("Switch-1", "Cloud-East", 9),
            ("Core-ISP", "Cloud-East", 5),
            ("Core-ISP", "Cloud-West", 4),
            ("Cloud-East", "Cloud-West", 6),
        ],
    },
    "Vulnerable Branch Network (7 Nodes)": {
        "description": "Topology containing single points of failure (articulation points) and critical single links (bridges) for resilience testing.",
        "nodes": {
            "HQ-Router": (-0.82, 0.0),
            "Branch-1": (-0.30, 0.58),
            "Branch-2": (-0.30, -0.58),
            "Relay-Hub": (0.22, 0.0),
            "Remote-Site": (0.80, 0.0),
            "Backup-Node": (0.80, 0.64),
            "Isolated-AP": (0.80, -0.64),
        },
        "edges": [
            ("HQ-Router", "Branch-1", 4),
            ("HQ-Router", "Branch-2", 5),
            ("Branch-1", "Branch-2", 3),
            ("Branch-1", "Relay-Hub", 6),
            ("Relay-Hub", "Remote-Site", 7),
            ("Remote-Site", "Backup-Node", 4),
        ],
    },
}

TEAM_MEMBERS = [
    {
        "name": "El Farrel Zemoraino",
        "initials": "EZ",
        "gradient": "linear-gradient(135deg, #2563EB, #1D4ED8)",
        "student_id": "021202600039",
        "role": "Lead System Architect & Algorithm Developer",
        "contributions": [
            "Designed the graph-theoretic computer network models, Java Island inter-city backbone, and interactive Streamlit architecture.",
            "Implemented Dijkstra's shortest-path routing engine and multi-route comparison logic.",
            "Built the Graph Neural Network (GNN) multi-hop congestion propagation simulator and mathematical formulations.",
            "Managed GitHub repository integration and Streamlit Community Cloud deployment.",
        ],
    },
    {
        "name": "Ilyas Syuhada Riswandi",
        "initials": "IR",
        "gradient": "linear-gradient(135deg, #0D9488, #0F766E)",
        "student_id": "021202600043",
        "role": "Network Optimization & Spanning Tree Analyst",
        "contributions": [
            "Formulated the Minimum Spanning Tree (Kruskal's and Prim's) models for loop-free Ethernet switching.",
            "Analyzed network resilience metrics including bridges, articulation points, and simulated link outages.",
            "Validated distance/latency weights, adjacency matrices, and vertex degree distributions across test topologies.",
            "Co-authored the Discrete Mathematics theoretical explanations and presentation flow.",
        ],
    },
    {
        "name": "Kiara Dias Agustin",
        "initials": "KA",
        "gradient": "linear-gradient(135deg, #4F46E5, #4338CA)",
        "student_id": "021202600005",
        "role": "Wireless Channel Modeling & Quality Assurance",
        "contributions": [
            "Developed the Graph Coloring model and chromatic number χ(G) analysis for interference-free Wi-Fi channel allocation.",
            "Tested interactive route selection, outage edge cases, and GNN layer depth sliders for accuracy.",
            "Structured the Discrete Mathematics graph taxonomy (Simple, Multigraph, Directed, and Weighted graphs).",
            "Refined visual clarity, color contrast, and documentation for the final group presentation.",
        ],
    },
]


# ---------------------------------------------------------
# Graph Construction & Visualization Helpers
# ---------------------------------------------------------
def create_java_graph(disabled_edges: list[tuple[str, str]] | None = None) -> nx.Graph:
    G = nx.Graph()
    for city, coords in JAVA_CITIES.items():
        G.add_node(city, pos=coords)

    disabled_set = {tuple(sorted(e)) for e in (disabled_edges or [])}
    for u, v, km in JAVA_LINKS:
        if tuple(sorted((u, v))) not in disabled_set:
            G.add_edge(u, v, weight=km)
    return G


def create_network_graph(
    scenario_name: str,
    disabled_edges: list[tuple[str, str]] | None = None,
    extra_edge: tuple[str, str, int] | None = None,
) -> nx.Graph:
    scenario = NETWORK_SCENARIOS[scenario_name]
    G = nx.Graph()
    for node, pos in scenario["nodes"].items():
        G.add_node(node, pos=pos)

    disabled_set = {tuple(sorted(e)) for e in (disabled_edges or [])}
    for u, v, w in scenario["edges"]:
        if tuple(sorted((u, v))) not in disabled_set:
            G.add_edge(u, v, weight=w)

    if extra_edge is not None:
        u, v, w = extra_edge
        if u != v:
            G.add_edge(u, v, weight=w)

    return G


def render_java_map_figure(
    G: nx.Graph,
    primary_edges: list[tuple[str, str]] | None = None,
    primary_color: str = "#F97316",
    secondary_routes: list[tuple[list[tuple[str, str]], str]] | None = None,
    origin_city: str = "",
    dest_city: str = "",
):
    fig, ax = plt.subplots(figsize=(11.2, 4.7))
    fig.patch.set_facecolor("#FFFFFF")
    ax.set_facecolor("#EFF6FF")

    # Draw stylized Java Island landmass silhouette
    island_poly = Polygon(
        JAVA_ISLAND_COASTLINE,
        closed=True,
        facecolor="#E2E8F0",
        edgecolor="#94A3B8",
        linewidth=1.4,
        alpha=0.65,
        zorder=1,
    )
    ax.add_patch(island_poly)

    pos = nx.get_node_attributes(G, "pos")

    primary_set = {tuple(sorted(e)) for e in (primary_edges or [])}
    secondary_sets = set()
    if secondary_routes:
        for r_edges, _ in secondary_routes:
            for e in r_edges:
                secondary_sets.add(tuple(sorted(e)))

    base_edges = [
        e
        for e in G.edges()
        if tuple(sorted(e)) not in primary_set and tuple(sorted(e)) not in secondary_sets
    ]

    nx.draw_networkx_edges(
        G,
        pos,
        edgelist=base_edges,
        width=1.6,
        style="dashed",
        edge_color="#64748B",
        ax=ax,
    )

    if secondary_routes:
        for r_edges, r_color in secondary_routes:
            nx.draw_networkx_edges(
                G,
                pos,
                edgelist=r_edges,
                width=3.2,
                alpha=0.78,
                edge_color=r_color,
                ax=ax,
            )

    if primary_edges:
        nx.draw_networkx_edges(
            G,
            pos,
            edgelist=primary_edges,
            width=4.8,
            edge_color=primary_color,
            ax=ax,
        )

    node_colors = []
    node_borders = []
    for n in G.nodes():
        if n == origin_city:
            node_colors.append("#16A34A")
            node_borders.append("#14532D")
        elif n == dest_city:
            node_colors.append("#DC2626")
            node_borders.append("#7F1D1D")
        else:
            node_colors.append("#2563EB")
            node_borders.append("#1E3A8A")

    nx.draw_networkx_nodes(
        G,
        pos,
        node_size=520,
        node_color=node_colors,
        edgecolors=node_borders,
        linewidths=2.0,
        ax=ax,
    )

    # Custom label offsets so overlapping Central/East Java labels stay clean
    custom_offsets = {
        "Serang": (-0.18, 0.16),
        "Jakarta": (0.0, 0.18),
        "Bogor": (-0.22, -0.18),
        "Bandung": (-0.15, -0.19),
        "Cirebon": (0.05, 0.17),
        "Purwokerto": (-0.15, -0.19),
        "Semarang": (0.0, 0.18),
        "Yogyakarta": (-0.24, -0.20),
        "Surakarta": (0.24, 0.14),
        "Madiun": (0.0, -0.19),
        "Surabaya": (0.12, 0.18),
        "Malang": (-0.05, -0.20),
        "Banyuwangi": (0.0, 0.18),
    }
    label_pos = {
        n: (x + custom_offsets.get(n, (0.0, 0.16))[0], y + custom_offsets.get(n, (0.0, 0.16))[1])
        for n, (x, y) in pos.items()
    }
    nx.draw_networkx_labels(
        G,
        label_pos,
        font_size=8.5,
        font_weight="bold",
        font_color="#0F172A",
        bbox=dict(boxstyle="round,pad=0.16", fc="#FFFFFF", ec="none", alpha=0.85),
        ax=ax,
    )

    raw_km = nx.get_edge_attributes(G, "weight")
    km_labels = {e: f"{w} km" for e, w in raw_km.items()}
    nx.draw_networkx_edge_labels(
        G,
        pos,
        edge_labels=km_labels,
        font_size=7.2,
        font_weight="bold",
        font_color="#1E293B",
        bbox=dict(boxstyle="round,pad=0.18", fc="#FFFFFF", ec="#CBD5E1", lw=0.8),
        ax=ax,
    )

    ax.set_xlim(105.0, 114.9)
    ax.set_ylim(-8.75, -5.65)
    ax.axis("off")
    plt.tight_layout()
    return fig


def render_graph_figure(
    G: nx.Graph,
    primary_edges: list[tuple[str, str]] | None = None,
    primary_color: str = "#F97316",
    secondary_routes: list[tuple[list[tuple[str, str]], str]] | None = None,
    dashed_edges: list[tuple[str, str]] | None = None,
    node_colors: list[str] | str = "#2563EB",
    node_borders: list[str] | str = "#1E40AF",
    node_font_color: str = "#0F172A",
    title: str = "",
):
    fig, ax = plt.subplots(figsize=(10.5, 5.0))
    fig.patch.set_facecolor("#FFFFFF")
    ax.set_facecolor("#F1F5F9")

    pos = nx.get_node_attributes(G, "pos")
    if len(pos) != len(G.nodes):
        pos = nx.spring_layout(G, seed=42)

    primary_set = {tuple(sorted(e)) for e in (primary_edges or [])}
    dashed_set = {tuple(sorted(e)) for e in (dashed_edges or [])}
    secondary_sets = set()
    if secondary_routes:
        for r_edges, _ in secondary_routes:
            for e in r_edges:
                secondary_sets.add(tuple(sorted(e)))

    base_edges = [
        e
        for e in G.edges()
        if tuple(sorted(e)) not in primary_set
        and tuple(sorted(e)) not in dashed_set
        and tuple(sorted(e)) not in secondary_sets
    ]

    nx.draw_networkx_edges(
        G,
        pos,
        edgelist=base_edges,
        width=1.8,
        style="dashed",
        edge_color="#94A3B8",
        ax=ax,
    )

    if dashed_edges:
        nx.draw_networkx_edges(
            G,
            pos,
            edgelist=dashed_edges,
            width=1.5,
            style="dotted",
            edge_color="#CBD5E1",
            ax=ax,
        )

    if secondary_routes:
        for r_edges, r_color in secondary_routes:
            nx.draw_networkx_edges(
                G,
                pos,
                edgelist=r_edges,
                width=3.2,
                alpha=0.75,
                edge_color=r_color,
                ax=ax,
            )

    if primary_edges:
        nx.draw_networkx_edges(
            G,
            pos,
            edgelist=primary_edges,
            width=4.6,
            edge_color=primary_color,
            ax=ax,
        )

    nx.draw_networkx_nodes(
        G,
        pos,
        node_size=1250,
        node_color=node_colors,
        edgecolors=node_borders,
        linewidths=2.2,
        ax=ax,
    )

    label_pos = {n: (x, y + 0.085) for n, (x, y) in pos.items()}
    nx.draw_networkx_labels(
        G,
        label_pos,
        font_size=8.8,
        font_weight="bold",
        font_color=node_font_color,
        bbox=dict(boxstyle="round,pad=0.18", fc="#FFFFFF", ec="none", alpha=0.82),
        ax=ax,
    )

    raw_weights = nx.get_edge_attributes(G, "weight")
    formatted_weights = {e: f"{w} ms" for e, w in raw_weights.items()}
    nx.draw_networkx_edge_labels(
        G,
        pos,
        edge_labels=formatted_weights,
        font_size=7.8,
        font_weight="bold",
        font_color="#1E293B",
        bbox=dict(boxstyle="round,pad=0.22", fc="#FFFFFF", ec="#CBD5E1", lw=0.9),
        ax=ax,
    )

    if title:
        ax.set_title(title, fontsize=11, fontweight="bold", color="#0F172A", pad=10)

    ax.margins(0.14)
    ax.axis("off")
    plt.tight_layout()
    return fig


def compute_top_k_routes(G: nx.Graph, source: str, target: str, k: int = 3):
    if source == target or not nx.has_path(G, source, target):
        return []
    paths_gen = nx.shortest_simple_paths(G, source=source, target=target, weight="weight")
    results = []
    for path in itertools.islice(paths_gen, k):
        total_weight = sum(G[u][v]["weight"] for u, v in zip(path[:-1], path[1:]))
        edges = list(zip(path[:-1], path[1:]))
        results.append({"path": path, "weight": total_weight, "edges": edges})
    return results


def run_gnn_propagation(G: nx.Graph, num_layers: int, aggregation: str):
    nodes = list(G.nodes())
    if not nodes:
        return {}, {}

    max_deg = max((G.degree[n] for n in nodes), default=1) or 1
    weighted_loads = {
        n: sum(d.get("weight", 1) for _, _, d in G.edges(n, data=True)) for n in nodes
    }
    max_load = max(weighted_loads.values(), default=1) or 1

    h0 = {
        n: round(0.55 * (G.degree[n] / max_deg) + 0.45 * (weighted_loads[n] / max_load), 3)
        for n in nodes
    }

    h_curr = dict(h0)
    for _ in range(num_layers):
        h_next = {}
        for v in nodes:
            neighbors = list(G.neighbors(v))
            if aggregation == "Degree-Normalized (GCN)":
                closed = [v] + neighbors
                z = sum(
                    h_curr[u] / math.sqrt((G.degree[v] + 1) * (G.degree[u] + 1))
                    for u in closed
                )
            else:
                if neighbors:
                    mean_nb = sum(h_curr[u] for u in neighbors) / len(neighbors)
                    z = 0.50 * h_curr[v] + 0.50 * mean_nb
                else:
                    z = h_curr[v]
            h_next[v] = round(math.tanh(1.25 * z), 3)
        h_curr = h_next

    return h0, h_curr


# ---------------------------------------------------------
# Sidebar Navigation Menu
# ---------------------------------------------------------
with st.sidebar:
    st.markdown("## Menu")
    selected_page = st.radio(
        "Navigate Presentation Sections",
        [
            "👥 Team Profiles",
            "🗺️ Java Island Shortest Path",
            "🌐 Network Route Finder",
            "🛡️ Resilience, MST & Wi-Fi",
            "📊 Graph Types & Matrix",
            "🧠 Graph Neural Networks (GNN)",
            "🏁 Conclusion",
        ],
        label_visibility="collapsed",
    )

# ---------------------------------------------------------
# Persistent Top Header Banner
# ---------------------------------------------------------
st.markdown("# 📘 Applications of Graph Theory in Computer Networks")
st.caption("Case study: internet connectivity, Java Island backbone routing, and AI-driven network intelligence")
st.divider()


# =========================================================
# PAGE 1: TEAM PROFILES
# =========================================================
if selected_page == "👥 Team Profiles":
    st.markdown("## Team Profiles")

    for member in TEAM_MEMBERS:
        bullets_html = "".join(f"<li>{item}</li>" for item in member["contributions"])
        st.markdown(
            f"""
            <div class="profile-card">
                <div class="avatar-circle" style="background: {member['gradient']};">
                    {member['initials']}
                </div>
                <h3 style="margin: 0 0 6px 0; color: #0F172A;">{member['name']}</h3>
                <p style="margin: 0 0 4px 0; color: #334155;"><strong>Student ID:</strong> {member['student_id']}</p>
                <p style="margin: 0 0 12px 0; color: #334155;"><strong>Role:</strong> {member['role']}</p>
                <p style="margin: 0 0 6px 0; color: #0F172A;"><strong>Contributions:</strong></p>
                <ul style="margin: 0; padding-left: 20px; color: #334155; line-height: 1.65;">
                    {bullets_html}
                </ul>
            </div>
            """,
            unsafe_allow_html=True,
        )


# =========================================================
# PAGE 2: SHORTEST PATH BETWEEN TWO CITIES ON JAVA ISLAND
# =========================================================
elif selected_page == "🗺️ Java Island Shortest Path":
    st.markdown("## Shortest Path Between Two Cities on Java Island")

    st.markdown(
        """
        <div class="concept-card">
            <strong>Basic Concept (Inter-City Fiber Backbone & Dijkstra's Algorithm):</strong> Each city on Java Island is modeled as a vertex <strong>v ∈ V</strong>, and each inter-city fiber-optic / highway corridor is an undirected weighted edge <strong>e ∈ E</strong> weighted by physical distance <strong>d(e)</strong> in kilometers.
            Dijkstra's algorithm finds the minimum-distance path and computes optical signal propagation delay (<strong>~200 km/ms</strong> in silica fiber).
        </div>
        """,
        unsafe_allow_html=True,
    )

    base_java_G = create_java_graph()
    city_names = list(base_java_G.nodes())
    java_edge_choices = ["None"] + [f"{u} ↔ {v}" for u, v in base_java_G.edges()]

    jc1, jc2, jc3 = st.columns(3)
    with jc1:
        origin_city = st.selectbox("Origin City", city_names, index=city_names.index("Jakarta"))
    with jc2:
        dest_city = st.selectbox("Destination City", city_names, index=city_names.index("Surabaya"))
    with jc3:
        blocked_corridor = st.selectbox("Avoid / Cut Corridor (optional)", java_edge_choices, index=0)

    js1, js2 = st.columns(2)
    with js1:
        java_num_routes = st.slider("Number of routes to compare", min_value=1, max_value=3, value=3, key="java_k")
    with js2:
        transit_speed_kmh = st.slider("Physical transit speed (km/h)", min_value=40, max_value=120, value=80, key="java_spd")

    disabled_java = []
    if blocked_corridor != "None":
        u_b, v_b = blocked_corridor.split(" ↔ ")
        disabled_java.append((u_b, v_b))

    G_java = create_java_graph(disabled_edges=disabled_java)
    java_routes = compute_top_k_routes(G_java, origin_city, dest_city, k=java_num_routes)

    if origin_city == dest_city:
        st.info(f"📍 Origin and destination are both **{origin_city}** (0 km, 0.00 ms optical latency).")
    elif not java_routes:
        st.error(f"⚠️ No available path between **{origin_city}** and **{dest_city}** when **{blocked_corridor}** is cut.")
    else:
        best_j = java_routes[0]
        j_path_str = " → ".join(best_j["path"])
        total_km = best_j["weight"]
        optical_latency_ms = round(total_km / 200.0, 2)
        travel_hours = round(total_km / transit_speed_kmh, 2)

        st.info(
            f"📍 Shortest path (Dijkstra): **{j_path_str}** = **{total_km} km** "
            f"(Optical fiber latency: **{optical_latency_ms} ms** | Physical transit at {transit_speed_kmh} km/h: **{travel_hours} hrs**)"
        )

        j_labels = [f"Route {i + 1}" for i in range(len(java_routes))]
        j_selected_label = st.radio(
            "**Highlight route on Java Island map**",
            j_labels,
            horizontal=True,
            key="java_radio",
        )
        j_show_all = st.checkbox("Show all routes on the map", value=True, key="java_show_all")

        j_sel_idx = j_labels.index(j_selected_label)
        j_palette = ["#F97316", "#8B5CF6", "#0D9488"]

        j_primary_edges = java_routes[j_sel_idx]["edges"]
        j_primary_color = j_palette[j_sel_idx % len(j_palette)]

        j_secondary = []
        if j_show_all:
            for idx, r in enumerate(java_routes):
                if idx != j_sel_idx:
                    j_secondary.append((r["edges"], j_palette[idx % len(j_palette)]))

        fig_java = render_java_map_figure(
            G_java,
            primary_edges=j_primary_edges,
            primary_color=j_primary_color,
            secondary_routes=j_secondary,
            origin_city=origin_city,
            dest_city=dest_city,
        )
        st.pyplot(fig_java)
        plt.close(fig_java)

        java_comp_df = pd.DataFrame(
            [
                {
                    "Route Option": f"Route {i + 1}",
                    "City Sequence": " → ".join(r["path"]),
                    "Intermediate Hops": len(r["edges"]),
                    "Total Distance (km)": r["weight"],
                    "Fiber Propagation Latency (ms)": round(r["weight"] / 200.0, 2),
                    f"Transit Time @ {transit_speed_kmh} km/h (hrs)": round(r["weight"] / transit_speed_kmh, 2),
                }
                for i, r in enumerate(java_routes)
            ]
        )
        st.dataframe(java_comp_df, use_container_width=True, hide_index=True)

        with st.expander("View Java Island Backbone Adjacency Matrix (Distance in km)"):
            java_adj = nx.to_pandas_adjacency(G_java, weight="weight", dtype=int)
            st.dataframe(java_adj, use_container_width=True)


# =========================================================
# PAGE 3: NETWORK ROUTE FINDER (CAMPUS / ISP ROUTER GRAPH)
# =========================================================
elif selected_page == "🌐 Network Route Finder":
    st.markdown("## Network Router Path Finder (Latency Optimization)")

    scenario_name = "University Campus Backbone (8 Nodes)"
    base_G = create_network_graph(scenario_name)
    all_nodes = list(base_G.nodes())
    edge_choices = ["None"] + [f"{u} ↔ {v}" for u, v in base_G.edges()]

    c1, c2, c3 = st.columns(3)
    with c1:
        source_node = st.selectbox("Source Router", all_nodes, index=0)
    with c2:
        target_node = st.selectbox("Destination Router", all_nodes, index=len(all_nodes) - 1)
    with c3:
        avoid_link = st.selectbox("Simulate cable outage (optional)", edge_choices, index=0)

    s1, s2 = st.columns(2)
    with s1:
        num_routes = st.slider("Number of routes to compare", min_value=1, max_value=3, value=3)
    with s2:
        bandwidth_gbps = st.slider("Link bandwidth capacity (Gbps)", min_value=10, max_value=100, value=50)

    disabled = []
    if avoid_link != "None":
        u_ex, v_ex = avoid_link.split(" ↔ ")
        disabled.append((u_ex, v_ex))

    G_route = create_network_graph(scenario_name, disabled_edges=disabled)
    routes = compute_top_k_routes(G_route, source_node, target_node, k=num_routes)

    if source_node == target_node:
        st.info(f"📡 Source and destination are both **{source_node}** (0 ms latency).")
    elif not routes:
        st.error(f"⚠️ No available route between **{source_node}** and **{target_node}** with the selected cable outage.")
    else:
        best = routes[0]
        route_str = " → ".join(best["path"])
        burst_ms = round((10 * 8) / bandwidth_gbps, 2)
        total_delivery = round(best["weight"] + burst_ms, 2)

        st.info(
            f"📡 Shortest route (Dijkstra): **{route_str}** = **{best['weight']} ms** propagation "
            f"(~{total_delivery} ms total delivery for a 10 MB burst at {bandwidth_gbps} Gbps)"
        )

        route_labels = [f"Route {i + 1}" for i in range(len(routes))]
        highlighted_label = st.radio(
            "**Highlight route on topology**",
            route_labels,
            horizontal=True,
        )
        show_all = st.checkbox("Show all routes on the topology", value=True)

        selected_idx = route_labels.index(highlighted_label)
        palette = ["#F97316", "#8B5CF6", "#10B981"]

        primary_edges = routes[selected_idx]["edges"]
        primary_color = palette[selected_idx % len(palette)]

        secondary = []
        if show_all:
            for idx, r in enumerate(routes):
                if idx != selected_idx:
                    secondary.append((r["edges"], palette[idx % len(palette)]))

        fig = render_graph_figure(
            G_route,
            primary_edges=primary_edges,
            primary_color=primary_color,
            secondary_routes=secondary,
            node_colors="#2563EB",
            node_borders="#1D4ED8",
        )
        st.pyplot(fig)
        plt.close(fig)

        comp_df = pd.DataFrame(
            [
                {
                    "Route Option": f"Route {i + 1}",
                    "Router Path": " → ".join(r["path"]),
                    "Hops": len(r["edges"]),
                    "Propagation Latency (ms)": r["weight"],
                }
                for i, r in enumerate(routes)
            ]
        )
        st.dataframe(comp_df, use_container_width=True, hide_index=True)


# =========================================================
# PAGE 4: RESILIENCE, MST & FREQUENCY COLORING
# =========================================================
elif selected_page == "🛡️ Resilience, MST & Wi-Fi":
    top_c1, top_c2 = st.columns([1.1, 1.3])
    with top_c1:
        scenario_choice = st.selectbox(
            "Network Topology Scenario",
            list(NETWORK_SCENARIOS.keys()),
            index=0,
        )
    base_scenario_G = create_network_graph(scenario_choice)
    with top_c2:
        outage_options = [f"{u} ↔ {v} ({d['weight']} ms)" for u, v, d in base_scenario_G.edges(data=True)]
        selected_outages = st.multiselect(
            "Disconnect cables (optional outage simulation)",
            outage_options,
        )

    disabled_pairs = []
    for item in selected_outages:
        pair_txt = item.split(" (")[0]
        u_o, v_o = pair_txt.split(" ↔ ")
        disabled_pairs.append((u_o, v_o))

    with st.expander("➕ Add Redundant Link (Optional)"):
        rc1, rc2, rc3 = st.columns(3)
        sc_nodes = list(NETWORK_SCENARIOS[scenario_choice]["nodes"].keys())
        with rc1:
            add_u = st.selectbox("From Router", sc_nodes, index=0)
        with rc2:
            add_v = st.selectbox("To Router", sc_nodes, index=len(sc_nodes) - 1)
        with rc3:
            add_w = st.slider("Link Latency (ms)", 1, 20, 4)
        enable_extra = st.checkbox("Enable custom redundant link")
        extra_tuple = (add_u, add_v, add_w) if (enable_extra and add_u != add_v) else None

    G_opt = create_network_graph(scenario_choice, disabled_edges=disabled_pairs, extra_edge=extra_tuple)

    method_mode = st.radio(
        "Select Discrete Mathematics Optimization Method",
        [
            "Minimum Spanning Tree (Loop-Free Backbone)",
            "Wireless Frequency Assignment (Graph Coloring)",
            "Connectivity & Vulnerability Audit (Bridges & Cut-Vertices)",
        ],
        horizontal=True,
    )

    if method_mode == "Minimum Spanning Tree (Loop-Free Backbone)":
        st.markdown(
            """
            <div class="concept-card">
                <strong>Basic Concept (MST — Kruskal's & Prim's Algorithms):</strong> Redundant physical loops cause broadcast storms in Ethernet networks.
                An MST selects a cycle-free subset of <strong>|V| − 1</strong> links connecting all routers at the minimum total cabling cost.
            </div>
            """,
            unsafe_allow_html=True,
        )
        algo_choice = st.radio(
            "MST Algorithm",
            ["Kruskal's Algorithm (Edge-Sorted)", "Prim's Algorithm (Vertex-Growing)"],
            horizontal=True,
        )
        algo_key = "kruskal" if "Kruskal" in algo_choice else "prim"
        mst = nx.minimum_spanning_tree(G_opt, weight="weight", algorithm=algo_key)
        mst_edges = list(mst.edges())
        mst_set = {tuple(sorted(e)) for e in mst_edges}
        blocked_edges = [e for e in G_opt.edges() if tuple(sorted(e)) not in mst_set]

        orig_cost = sum(d["weight"] for _, _, d in G_opt.edges(data=True))
        opt_cost = sum(d["weight"] for _, _, d in mst.edges(data=True))
        saved = orig_cost - opt_cost

        st.success(
            f"✅ Optimal Loop-Free Spanning Tree ({algo_choice.split()[0]}): **{opt_cost} ms** total cost "
            f"(**{saved} ms saved**, {len(blocked_edges)} redundant loop links blocked)"
        )

        fig = render_graph_figure(
            G_opt,
            primary_edges=mst_edges,
            primary_color="#059669",
            dashed_edges=blocked_edges,
            node_colors="#10B981",
            node_borders="#047857",
        )
        st.pyplot(fig)
        plt.close(fig)

        mst_df = pd.DataFrame(
            [
                {"Link": f"{u} ↔ {v}", "Latency / Cost (ms)": d["weight"], "STP Port State": "Forwarding (Active)"}
                for u, v, d in mst.edges(data=True)
            ]
        )
        st.dataframe(mst_df, use_container_width=True, hide_index=True)

    elif method_mode == "Wireless Frequency Assignment (Graph Coloring)":
        st.markdown(
            """
            <div class="concept-card">
                <strong>Basic Concept (Proper Vertex Coloring & Chromatic Number χ(G)):</strong> Adjacent Wi-Fi Access Points with overlapping coverage cannot share the same frequency channel without co-channel interference.
                Vertex coloring assigns non-conflicting channels using the minimum number of colors <strong>χ(G)</strong>.
            </div>
            """,
            unsafe_allow_html=True,
        )
        coloring = nx.coloring.greedy_color(G_opt, strategy="largest_first")
        num_channels = max(coloring.values()) + 1 if coloring else 0

        palette = [
            ("Channel 1 (2.412 GHz)", "#2563EB", "#1E40AF"),
            ("Channel 6 (2.437 GHz)", "#059669", "#065F46"),
            ("Channel 11 (2.462 GHz)", "#F97316", "#9A3412"),
            ("Channel 36 (5.180 GHz)", "#7C3AED", "#5B21B6"),
            ("Channel 40 (5.200 GHz)", "#DB2777", "#9D174D"),
        ]
        n_fills = [palette[coloring[n] % len(palette)][1] for n in G_opt.nodes()]
        n_borders = [palette[coloring[n] % len(palette)][2] for n in G_opt.nodes()]

        st.success(
            f"✅ Interference-Free Frequency Plan: Minimum channels needed **χ(G) = {num_channels} channels** (0 adjacent conflicts)"
        )

        fig = render_graph_figure(
            G_opt,
            node_colors=n_fills,
            node_borders=n_borders,
        )
        st.pyplot(fig)
        plt.close(fig)

        ch_df = pd.DataFrame(
            [
                {
                    "Access Point": n,
                    "Overlapping Neighbors": G_opt.degree[n],
                    "Assigned Wi-Fi Channel": palette[coloring[n] % len(palette)][0],
                }
                for n in G_opt.nodes()
            ]
        )
        st.dataframe(ch_df, use_container_width=True, hide_index=True)

    else:
        st.markdown(
            """
            <div class="concept-card">
                <strong>Basic Concept (Bridges & Articulation Points):</strong> A <strong>Bridge</strong> is a single cable whose removal splits the network into disconnected subnets.
                An <strong>Articulation Point</strong> is a critical router whose failure disconnects parts of the network.
            </div>
            """,
            unsafe_allow_html=True,
        )
        bridges = list(nx.bridges(G_opt))
        cut_vertices = list(nx.articulation_points(G_opt))
        is_connected = nx.is_connected(G_opt) if len(G_opt.nodes) > 0 else False

        if is_connected and not bridges and not cut_vertices:
            st.success("✅ High Redundancy: Network is connected with zero single points of failure.")
        else:
            st.warning(
                f"⚠️ Resilience Audit: Connected = **{is_connected}** | "
                f"Critical Bridges = **{len(bridges)}** | Articulation Points = **{len(cut_vertices)}**"
            )

        n_fills = ["#DC2626" if n in cut_vertices else "#2563EB" for n in G_opt.nodes()]
        n_borders = ["#991B1B" if n in cut_vertices else "#1E40AF" for n in G_opt.nodes()]
        fig = render_graph_figure(
            G_opt,
            primary_edges=bridges,
            primary_color="#DC2626",
            node_colors=n_fills,
            node_borders=n_borders,
            title="Red Nodes = Articulation Points | Red Links = Critical Bridges",
        )
        st.pyplot(fig)
        plt.close(fig)


# =========================================================
# PAGE 5: WEIGHTED GRAPH & TYPES OF GRAPHS IN DISCRETE MATH
# =========================================================
elif selected_page == "📊 Graph Types & Matrix":
    st.markdown("## Weighted Graph of Computer Network")

    G_weighted = create_network_graph("University Campus Backbone (8 Nodes)")
    w_nodes = list(G_weighted.nodes())

    wc1, wc2 = st.columns(2)
    with wc1:
        w_from = st.selectbox("From", w_nodes, index=0)
    with wc2:
        w_to = st.selectbox("To", w_nodes, index=len(w_nodes) - 1)

    if w_from == w_to:
        st.write(f"Shortest path: **{w_from}** (0 ms)")
        w_path_edges = []
    else:
        w_path = nx.dijkstra_path(G_weighted, source=w_from, target=w_to, weight="weight")
        w_dist = nx.dijkstra_path_length(G_weighted, source=w_from, target=w_to, weight="weight")
        w_path_edges = list(zip(w_path[:-1], w_path[1:]))
        st.write(f"Shortest path: **{' → '.join(w_path)} ({w_dist} ms)**")

    fig_w = render_graph_figure(
        G_weighted,
        primary_edges=w_path_edges,
        primary_color="#F97316",
        node_colors="#2563EB",
        node_borders="#1D4ED8",
    )
    st.pyplot(fig_w)
    plt.close(fig_w)

    degree_summary = " | ".join(f"{n}: {deg}" for n, deg in G_weighted.degree())
    st.caption(degree_summary)

    with st.expander("View Weighted Adjacency Matrix (Latency in ms)"):
        adj_matrix = nx.to_pandas_adjacency(G_weighted, weight="weight", dtype=int)
        st.dataframe(adj_matrix, use_container_width=True)

    st.divider()

    st.markdown("## Types of Graphs in Discrete Mathematics")

    st.markdown("### 1. Simple Graph")
    st.write(
        "A simple graph has **no self-loops** and **no multiple edges** between the same pair of routers. "
        "Every physical link connects two distinct network nodes, and the degree deg(v) counts how many direct neighbors router v has."
    )

    st.markdown("### 2. Multigraph")
    st.write(
        "A multigraph allows **multiple parallel edges** between the same pair of vertices. "
        "In enterprise networking, this models **Link Aggregation (LACP)** or dual-ISP failover cables connecting the same two core switches for higher bandwidth."
    )

    st.markdown("### 3. Directed Graph (Digraph)")
    st.write(
        "A directed graph assigns an orientation (u → v) to each edge. "
        "This models **asymmetric internet routing**, where upload latency from a client to a cloud server differs from the download path back."
    )

    st.markdown("### 4. Weighted Graph")
    st.write(
        "A weighted graph assigns a numerical cost w(e) to every edge. "
        "Our campus and Java Island backbone networks are weighted graphs where edge weights represent **latency (ms)** or **distance (km)** used by Dijkstra's algorithm and Kruskal's MST."
    )


# =========================================================
# PAGE 6: GRAPH NEURAL NETWORKS (GNN)
# =========================================================
elif selected_page == "🧠 Graph Neural Networks (GNN)":
    st.markdown("## Graph Neural Networks (GNN): Multi-Hop Congestion Prediction")

    G_gnn = create_network_graph("University Campus Backbone (8 Nodes)")
    gnn_nodes = list(G_gnn.nodes())

    gc1, gc2, gc3 = st.columns(3)
    with gc1:
        focus_router = st.selectbox("Inspect target router", gnn_nodes, index=4)
    with gc2:
        k_layers = st.slider("Message-passing layers (K-hop depth)", min_value=1, max_value=3, value=2)
    with gc3:
        agg_type = st.selectbox(
            "Aggregation rule",
            ["Mean Neighborhood (GraphSAGE)", "Degree-Normalized (GCN)"],
        )

    h0_map, hk_map = run_gnn_propagation(G_gnn, k_layers, agg_type)

    focus_edges = [(focus_router, nb) for nb in G_gnn.neighbors(focus_router)]
    gnn_fills = []
    gnn_borders = []
    for n in G_gnn.nodes():
        score = hk_map[n]
        if n == focus_router:
            gnn_fills.append("#7C3AED")
            gnn_borders.append("#4C1D95")
        elif score >= 0.65:
            gnn_fills.append("#DC2626")
            gnn_borders.append("#991B1B")
        elif score >= 0.45:
            gnn_fills.append("#F59E0B")
            gnn_borders.append("#B45309")
        else:
            gnn_fills.append("#10B981")
            gnn_borders.append("#065F46")

    fig_gnn = render_graph_figure(
        G_gnn,
        primary_edges=focus_edges,
        primary_color="#7C3AED",
        node_colors=gnn_fills,
        node_borders=gnn_borders,
        title=f"Purple = Inspected Router ({focus_router}) | Red = High Risk | Amber = Moderate | Green = Healthy",
    )
    st.pyplot(fig_gnn)
    plt.close(fig_gnn)

    st.markdown("### Explanation")
    st.write(
        "Unlike classical shortest-path algorithms that rely on static link weights, a **Graph Neural Network (GNN)** learns directly over the network topology "
        "by passing traffic-load messages between neighboring routers across **K** neural layers:"
    )
    st.latex(
        r"h_v^{(k)} = \sigma\!\left( W^{(k)} \cdot \mathrm{AGG}\!\left(\left\{ h_u^{(k-1)} : u \in \mathcal{N}(v) \cup \{v\} \right\}\right) \right)"
    )
    st.write(
        f"Vertices: **{len(G_gnn.nodes)} routers** | Edges: **{len(G_gnn.edges)} links** | "
        f"Degree of **{focus_router}**: **{G_gnn.degree[focus_router]}** | Receptive field: **{k_layers}-hop neighborhood**."
    )

    st.markdown("### Node Feature & Embedding Matrix")
    gnn_matrix_df = pd.DataFrame(
        [
            {
                "Router": n,
                "Degree deg(v)": G_gnn.degree[n],
                "Initial Load h(0)": h0_map[n],
                f"GNN Embedding h({k_layers})": hk_map[n],
                "Bottleneck Risk": "High" if hk_map[n] >= 0.65 else ("Moderate" if hk_map[n] >= 0.45 else "Low"),
            }
            for n in gnn_nodes
        ]
    ).sort_values(by=f"GNN Embedding h({k_layers})", ascending=False)
    st.dataframe(gnn_matrix_df, use_container_width=True, hide_index=True)

    st.markdown(f"### AI Traffic Advisory for {focus_router}")
    neighbors_list = list(G_gnn.neighbors(focus_router))
    st.write(f"Direct 1-hop neighbors of **{focus_router}**: {', '.join(neighbors_list)}")
    st.write(
        f"Initial local load **h(0) = {h0_map[focus_router]}** → Updated {k_layers}-hop GNN score **h({k_layers}) = {hk_map[focus_router]}**"
    )
    if hk_map[focus_router] >= 0.65:
        st.warning(
            f"High multi-hop congestion centrality detected around {focus_router}. "
            "Recommended action: Offload secondary traffic onto alternate non-overlapping backbone paths."
        )
    else:
        st.success(
            f"{focus_router} operates within balanced neighborhood traffic thresholds across {k_layers} hops."
        )


# =========================================================
# PAGE 7: CONCLUSION
# =========================================================
elif selected_page == "🏁 Conclusion":
    st.markdown("## Conclusion")

    st.markdown(
        """
        <div class="conclusion-box">
            Graph Theory and Graph Neural Networks provide the mathematical backbone of modern computer networks and internet connectivity.
            By modeling routers and cities as vertices and communication links as weighted edges, we can compute fastest routes across
            <strong>Java Island</strong> and campus networks with <strong>Dijkstra's Algorithm</strong>, eliminate broadcast storms with
            <strong>Minimum Spanning Trees</strong>, prevent wireless interference via <strong>Graph Coloring</strong>, audit structural weak points,
            and forecast multi-hop congestion using <strong>Graph Neural Networks</strong>.
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        """
        <div class="closing-hero">
            <div style="font-size: 2.3rem; margin-bottom: 10px;">🌐 📡 🧠</div>
            <h3 style="margin: 0 0 8px 0; color: #0F172A;">Thank you for watching our graph story!</h3>
            <p style="margin: 0 0 4px 0; color: #475569;">Every router needs a connection, and we're happy we connected with you 🤝</p>
            <p style="margin: 0; color: #475569;">Our network keeps your packets flying at light speed ⚡</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if st.button("🎉 Give Appreciation", type="primary"):
        st.balloons()
        st.success("Thank you for the appreciation! — El Farrel, Ilyas, and Kiara")
