import math
import streamlit as st
import networkx as nx
import matplotlib.pyplot as plt
import pandas as pd

# ---------------------------------------------------------
# Page Configuration & Soft-Light Custom Styling
# ---------------------------------------------------------
st.set_page_config(
    page_title="Graph Theory & GNN in Computer Networks",
    page_icon="🌐",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    .stApp {
        background-color: #F8FAFC;
        color: #1E293B;
    }
    .concept-box {
        background-color: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-left: 5px solid #2563EB;
        border-radius: 10px;
        padding: 16px 20px;
        margin-bottom: 18px;
        box-shadow: 0 1px 3px rgba(15, 23, 42, 0.04);
    }
    .concept-title {
        font-size: 0.95rem;
        font-weight: 700;
        color: #1D4ED8;
        margin-bottom: 6px;
    }
    .sidebar-presenter-card {
        background-color: #F8FAFC;
        border: 1px solid #CBD5E1;
        border-left: 4px solid #2563EB;
        border-radius: 8px;
        padding: 12px 14px;
        margin-top: 8px;
    }
    .sidebar-presenter-title {
        font-size: 0.78rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.06em;
        color: #2563EB;
        margin-bottom: 8px;
    }
    .sidebar-member-item {
        background-color: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 6px;
        padding: 7px 10px;
        margin-bottom: 6px;
        font-size: 0.85rem;
        color: #0F172A;
        line-height: 1.35;
    }
    .sidebar-member-item:last-child {
        margin-bottom: 0;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ---------------------------------------------------------
# Preset Network Topologies
# ---------------------------------------------------------
PRESETS = {
    "University Campus Backbone (8 Nodes)": {
        "description": "Fiber-optic campus network connecting core routers, faculty buildings, and data servers. Weights represent link latency (ms) / cabling cost.",
        "nodes": {
            "Core-Router": (0.0, 0.5),
            "Server-Room": (-0.6, 0.9),
            "Library": (0.6, 0.9),
            "Eng-Building": (-0.9, 0.2),
            "Science-Lab": (0.0, 0.0),
            "Admin-Hall": (0.9, 0.2),
            "Student-Dorm": (-0.5, -0.6),
            "Auditorium": (0.5, -0.6),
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
    "Enterprise Cloud Mesh (7 Nodes)": {
        "description": "High-redundancy regional ISP topology with multiple alternate routing paths between edge gateways and cloud data centers.",
        "nodes": {
            "Gateway-A": (-0.9, 0.4),
            "Gateway-B": (-0.9, -0.4),
            "Switch-1": (-0.3, 0.6),
            "Switch-2": (-0.3, -0.6),
            "Core-ISP": (0.2, 0.0),
            "Cloud-East": (0.85, 0.5),
            "Cloud-West": (0.85, -0.5),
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
        "description": "Topology containing single points of failure (articulation points) and critical single cables (bridges) to demonstrate vulnerability analysis.",
        "nodes": {
            "HQ-Router": (-0.8, 0.0),
            "Branch-1": (-0.3, 0.6),
            "Branch-2": (-0.3, -0.6),
            "Relay-Hub": (0.2, 0.0),
            "Remote-Site": (0.8, 0.0),
            "Backup-Node": (0.8, 0.65),
            "Isolated-AP": (0.8, -0.65),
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


def build_graph(
    preset_name: str,
    disabled_edges: list[tuple[str, str]],
    extra_edge: tuple[str, str, int] | None,
):
    preset = PRESETS[preset_name]
    G = nx.Graph()
    for node, pos in preset["nodes"].items():
        G.add_node(node, pos=pos)

    disabled_set = {tuple(sorted(e)) for e in disabled_edges}
    for u, v, w in preset["edges"]:
        if tuple(sorted((u, v))) not in disabled_set:
            G.add_edge(u, v, weight=w)

    if extra_edge is not None:
        u, v, w = extra_edge
        if u != v:
            G.add_edge(u, v, weight=w)

    return G


def draw_network(
    G: nx.Graph,
    highlight_edges: list[tuple[str, str]] | None = None,
    highlight_color: str = "#2563EB",
    node_colors: list[str] | str = "#DBEAFE",
    node_edge_colors: list[str] | str = "#1D4ED8",
    dashed_edges: list[tuple[str, str]] | None = None,
    title: str = "",
):
    fig, ax = plt.subplots(figsize=(9.5, 5.2))
    fig.patch.set_facecolor("#FFFFFF")
    ax.set_facecolor("#F8FAFC")

    pos = nx.get_node_attributes(G, "pos")
    if len(pos) != len(G.nodes):
        pos = nx.spring_layout(G, seed=42)

    highlight_set = {tuple(sorted(e)) for e in (highlight_edges or [])}
    dashed_set = {tuple(sorted(e)) for e in (dashed_edges or [])}

    regular_edges = [
        e
        for e in G.edges()
        if tuple(sorted(e)) not in highlight_set and tuple(sorted(e)) not in dashed_set
    ]

    nx.draw_networkx_edges(
        G, pos, edgelist=regular_edges, width=2.0, edge_color="#94A3B8", ax=ax
    )

    if dashed_edges:
        nx.draw_networkx_edges(
            G,
            pos,
            edgelist=dashed_edges,
            width=1.6,
            style="dashed",
            edge_color="#CBD5E1",
            ax=ax,
        )

    if highlight_edges:
        nx.draw_networkx_edges(
            G,
            pos,
            edgelist=highlight_edges,
            width=4.0,
            edge_color=highlight_color,
            ax=ax,
        )

    nx.draw_networkx_nodes(
        G,
        pos,
        node_size=1450,
        node_color=node_colors,
        edgecolors=node_edge_colors,
        linewidths=2.2,
        ax=ax,
    )

    nx.draw_networkx_labels(
        G, pos, font_size=8.5, font_weight="bold", font_color="#0F172A", ax=ax
    )

    edge_labels = nx.get_edge_attributes(G, "weight")
    nx.draw_networkx_edge_labels(
        G,
        pos,
        edge_labels=edge_labels,
        font_size=8.5,
        font_color="#334155",
        bbox=dict(boxstyle="round,pad=0.2", fc="#FFFFFF", ec="#CBD5E1", lw=0.8),
        ax=ax,
    )

    ax.set_title(title, fontsize=11.5, fontweight="bold", color="#0F172A", pad=12)
    ax.axis("off")
    plt.tight_layout()
    return fig


def run_gnn_message_passing(G: nx.Graph, num_layers: int, aggregation: str):
    """
    Simulates K-layer neural message passing on graph G to estimate
    congestion / bottleneck risk per router node.
    """
    nodes = list(G.nodes())
    if not nodes:
        return {}, {}

    max_deg = max((G.degree[n] for n in nodes), default=1) or 1
    weighted_loads = {
        n: sum(d.get("weight", 1) for _, _, d in G.edges(n, data=True)) for n in nodes
    }
    max_w_load = max(weighted_loads.values(), default=1) or 1

    # Initial node feature h^(0) in [0, 1] combining local connection degree & link latency load
    h0 = {}
    for n in nodes:
        deg_norm = G.degree[n] / max_deg
        load_norm = weighted_loads[n] / max_w_load
        h0[n] = round(0.55 * deg_norm + 0.45 * load_norm, 3)

    h_curr = dict(h0)
    for _ in range(num_layers):
        h_next = {}
        for v in nodes:
            neighbors = list(G.neighbors(v))
            if aggregation == "Degree-Normalized (GCN)":
                closed_neighborhood = [v] + neighbors
                agg_val = sum(
                    h_curr[u] / math.sqrt((G.degree[v] + 1) * (G.degree[u] + 1))
                    for u in closed_neighborhood
                )
                z = agg_val
            else:
                # Mean Neighborhood Aggregation (GraphSAGE-style)
                if neighbors:
                    neighbor_mean = sum(h_curr[u] for u in neighbors) / len(neighbors)
                    z = 0.50 * h_curr[v] + 0.50 * neighbor_mean
                else:
                    z = h_curr[v]

            # Non-linear neural activation (tanh)
            h_next[v] = round(math.tanh(1.25 * z), 3)
        h_curr = h_next

    return h0, h_curr


# ---------------------------------------------------------
# Page Header
# ---------------------------------------------------------
st.title("🌐 Graph Theory & GNN in Computer Networks")
st.caption(
    "Discrete Mathematics & Graph Machine Learning Simulation — Modeling Network Topologies, Loop-Free Spanning Trees, Shortest-Path Routing, Wireless Frequency Allocation, and Graph Neural Networks."
)

# ---------------------------------------------------------
# Sidebar: Network Configuration, Redundant Link & Presented By
# ---------------------------------------------------------
with st.sidebar:
    st.header("⚙️ Network Topology Setup")
    selected_preset = st.selectbox(
        "Choose Network Scenario",
        list(PRESETS.keys()),
        index=0,
    )
    st.info(PRESETS[selected_preset]["description"])

    base_edges = PRESETS[selected_preset]["edges"]
    edge_options = [f"{u} ↔ {v} (cost: {w})" for u, v, w in base_edges]

    st.subheader("🔌 Simulate Cable Outage")
    disabled_labels = st.multiselect(
        "Select links to disconnect:",
        edge_options,
        help="Disable one or more links to test network resilience, rerouting, and single points of failure.",
    )
    disabled_edges = []
    for label in disabled_labels:
        pair_part = label.split(" (cost:")[0]
        u, v = pair_part.split(" ↔ ")
        disabled_edges.append((u, v))

    st.subheader("➕ Add Redundant Link")
    node_list = list(PRESETS[selected_preset]["nodes"].keys())
    add_link = st.checkbox("Add custom fiber/wireless link")
    extra_edge = None
    if add_link:
        col_u, col_v = st.columns(2)
        with col_u:
            new_u = st.selectbox("From Node", node_list, index=0)
        with col_v:
            new_v = st.selectbox("To Node", node_list, index=len(node_list) - 1)
        new_w = st.slider("Link Cost / Latency (ms)", min_value=1, max_value=20, value=4)
        if new_u != new_v:
            extra_edge = (new_u, new_v, new_w)
        else:
            st.warning("Self-loops are ignored in simple network graphs.")

    st.divider()

    # Presented By Card (Displayed ONLY here at the bottom left under Redundant Link)
    st.markdown(
        """
        <div class="sidebar-presenter-card">
            <div class="sidebar-presenter-title">Presented By</div>
            <div class="sidebar-member-item">
                <strong>1. El Farrel Zemoraino</strong><br>
                <span style="color:#475569; font-size:0.8rem;">ID: 021202600039</span>
            </div>
            <div class="sidebar-member-item">
                <strong>2. Ilyas Syuhada Riswandi</strong><br>
                <span style="color:#475569; font-size:0.8rem;">ID: 021202600043</span>
            </div>
            <div class="sidebar-member-item">
                <strong>3. Kiara Dias Agustin</strong><br>
                <span style="color:#475569; font-size:0.8rem;">ID: 021202600005</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

G = build_graph(selected_preset, disabled_edges, extra_edge)

# ---------------------------------------------------------
# Top Summary Metrics
# ---------------------------------------------------------
is_conn = nx.is_connected(G) if len(G.nodes) > 0 else False
num_components = nx.number_connected_components(G)
bridges = list(nx.bridges(G))
articulation_pts = list(nx.articulation_points(G))
total_cable_cost = sum(d["weight"] for _, _, d in G.edges(data=True))

m1, m2, m3, m4, m5 = st.columns(5)
m1.metric("Routers / Nodes |V|", len(G.nodes))
m2.metric("Active Links |E|", len(G.edges))
m3.metric("Network Status", "Connected" if is_conn else f"Split ({num_components} parts)")
m4.metric("Critical Bridges", len(bridges))
m5.metric("Total Link Cost", f"{total_cable_cost} ms")

st.divider()

# ---------------------------------------------------------
# Main Interactive Tabs
# ---------------------------------------------------------
tab1, tab2, tab3, tab4, tab5 = st.tabs(
    [
        "1️⃣ Connectivity & Vulnerability",
        "2️⃣ Minimum Spanning Tree (MST)",
        "3️⃣ Shortest Path (Dijkstra)",
        "4️⃣ Frequency Coloring",
        "5️⃣ Graph Neural Networks (GNN)",
    ]
)

# =========================================================
# TAB 1: Connectivity, Bridges, Articulation Points & Matrices
# =========================================================
with tab1:
    st.subheader("Graph Representation & Connectivity Diagnostics")
    st.markdown(
        """
        <div class="concept-box">
            <div class="concept-title">📘 Basic Concept: Graph Topology & Structural Vulnerability</div>
            A computer network is represented as an undirected weighted graph <strong>G = (V, E)</strong>, where vertices <strong>V</strong> are routers or switches and edges <strong>E</strong> are physical or wireless links with weight <strong>w(e)</strong> (latency or cabling cost).
            <ul>
                <li><strong>Connectedness:</strong> A network is connected if a path exists between every pair of devices.</li>
                <li><strong>Bridge (Cut-Edge):</strong> A single cable whose failure splits the network into isolated subnets.</li>
                <li><strong>Articulation Point (Cut-Vertex):</strong> A critical router whose failure disconnects parts of the network (a single point of failure).</li>
            </ul>
        </div>
        """,
        unsafe_allow_html=True,
    )

    col_graph, col_diag = st.columns([1.45, 1.0])

    with col_graph:
        node_cols = [
            "#FECACA" if n in articulation_pts else "#DBEAFE" for n in G.nodes()
        ]
        node_borders = [
            "#DC2626" if n in articulation_pts else "#1D4ED8" for n in G.nodes()
        ]
        fig1 = draw_network(
            G,
            highlight_edges=bridges,
            highlight_color="#DC2626",
            node_colors=node_cols,
            node_edge_colors=node_borders,
            title="Network Topology (Red = Critical Bridges & Single Points of Failure)",
        )
        st.pyplot(fig1)

    with col_diag:
        st.markdown("#### 🛡️ Resilience Audit")
        if is_conn:
            st.success("✅ **Global Reachability:** Every node can communicate with every other node.")
        else:
            comps = [sorted(list(c)) for c in nx.connected_components(G)]
            st.error(f"⚠️ **Disconnected Network:** Partitioned into {num_components} isolated subnetworks:")
            for idx, c in enumerate(comps, 1):
                st.write(f"- **Subnet {idx}:** {', '.join(c)}")

        st.markdown("**Critical Single Points of Failure (Articulation Points):**")
        if articulation_pts:
            st.warning(", ".join(articulation_pts))
        else:
            st.info("None — no single router outage disconnects the graph.")

        st.markdown("**Critical Single Links (Bridges):**")
        if bridges:
            st.warning(", ".join([f"{u} ↔ {v}" for u, v in bridges]))
        else:
            st.info("None — every link is protected by at least one redundant cycle.")

        deg_df = pd.DataFrame(
            [{"Node": n, "Degree deg(v)": d} for n, d in G.degree()]
        ).sort_values(by="Degree deg(v)", ascending=False)
        st.dataframe(deg_df, use_container_width=True, hide_index=True)

    with st.expander("📊 View Weighted Adjacency Matrix"):
        adj_df = nx.to_pandas_adjacency(G, weight="weight", dtype=int)
        st.dataframe(adj_df, use_container_width=True)

# =========================================================
# TAB 2: Minimum Spanning Tree (Loop Prevention & Cabling)
# =========================================================
with tab2:
    st.subheader("Minimum Spanning Tree (MST) — Loop Prevention & Minimum Cabling Cost")
    st.markdown(
        """
        <div class="concept-box">
            <div
