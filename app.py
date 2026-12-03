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
                z = sum(
                    h_curr[u] / math.sqrt((G.degree[v] + 1) * (G.degree[u] + 1))
                    for u in closed_neighborhood
                )
            else:
                if neighbors:
                    neighbor_mean = sum(h_curr[u] for u in neighbors) / len(neighbors)
                    z = 0.50 * h_curr[v] + 0.50 * neighbor_mean
                else:
                    z = h_curr[v]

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
        plt.close(fig1)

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
            <div class="concept-title">📘 Basic Concept: Spanning Trees, Kruskal's & Prim's Algorithms</div>
            Physical loops in Ethernet networks cause <strong>broadcast storms</strong> where packets circulate endlessly. A <strong>Minimum Spanning Tree (MST)</strong> selects a cycle-free subset of <strong>|V| − 1</strong> links that keeps every device connected at the lowest total cabling cost (the foundation of IEEE 802.1D Spanning Tree Protocol).
            <ul>
                <li><strong>Kruskal's Algorithm (Edge-Based Greedy):</strong> Sorts all links from lowest to highest cost and adds each link unless it forms a cycle.</li>
                <li><strong>Prim's Algorithm (Vertex-Based Greedy):</strong> Starts from one root switch and repeatedly attaches the cheapest link connecting the tree to an unvisited node.</li>
            </ul>
        </div>
        """,
        unsafe_allow_html=True,
    )

    mst_algo = st.radio(
        "Select MST Algorithm:",
        ["Kruskal's Algorithm (Edge-Sorted Greedy)", "Prim's Algorithm (Vertex-Growing Greedy)"],
        horizontal=True,
    )
    algo_key = "kruskal" if "Kruskal" in mst_algo else "prim"

    mst_graph = nx.minimum_spanning_tree(G, weight="weight", algorithm=algo_key)
    mst_edges = list(mst_graph.edges())
    mst_set = {tuple(sorted(e)) for e in mst_edges}
    redundant_edges = [e for e in G.edges() if tuple(sorted(e)) not in mst_set]

    mst_cost = sum(d["weight"] for _, _, d in mst_graph.edges(data=True))
    savings = total_cable_cost - mst_cost
    savings_pct = (savings / total_cable_cost * 100) if total_cable_cost > 0 else 0.0

    c1, c2, c3 = st.columns(3)
    c1.metric("Original Total Cost", f"{total_cable_cost} ms")
    c2.metric("Optimal MST Cost", f"{mst_cost} ms", delta=f"-{savings} ms saved")
    c3.metric("Redundant Links Blocked", f"{len(redundant_edges)} links ({savings_pct:.1f}% cost reduction)")

    col_mst_plot, col_mst_table = st.columns([1.45, 1.0])
    with col_mst_plot:
        fig2 = draw_network(
            G,
            highlight_edges=mst_edges,
            highlight_color="#059669",
            dashed_edges=redundant_edges,
            node_colors="#D1FAE5",
            node_edge_colors="#047857",
            title=f"Active Spanning Tree ({mst_algo.split()[0]}) — Dashed Links Blocked to Prevent Loops",
        )
        st.pyplot(fig2)
        plt.close(fig2)

    with col_mst_table:
        st.markdown("#### Selected Backbone Links")
        mst_rows = [
            {"Step": idx + 1, "Link": f"{u} ↔ {v}", "Cost / Latency": d["weight"]}
            for idx, (u, v, d) in enumerate(mst_graph.edges(data=True))
        ]
        if algo_key == "kruskal":
            mst_rows.sort(key=lambda r: r["Cost / Latency"])
            for idx, row in enumerate(mst_rows, 1):
                row["Step"] = idx
        st.dataframe(pd.DataFrame(mst_rows), use_container_width=True, hide_index=True)

        if not is_conn:
            st.info(
                "Note: Because the current network is disconnected, this displays a **Minimum Spanning Forest** across isolated components."
            )

# =========================================================
# TAB 3: Shortest Path Routing (Dijkstra's Algorithm)
# =========================================================
with tab3:
    st.subheader("Shortest Path Routing — Dijkstra's Algorithm")
    st.markdown(
        """
        <div class="concept-box">
            <div class="concept-title">📘 Basic Concept: Greedy Relaxation & Link-State Packet Routing</div>
            Internet routing protocols like <strong>OSPF (Open Shortest Path First)</strong> model link delay as non-negative edge weights and apply <strong>Dijkstra's Algorithm</strong> to find the fastest path between a source router <strong>s</strong> and destination router <strong>t</strong>.
            <ul>
                <li><strong>Iterative Relaxation:</strong> Starting with distance 0 at <strong>s</strong> and ∞ elsewhere, the algorithm repeatedly locks in the closest unvisited router <strong>u</strong> and updates neighbor distances via <code>dist[v] = min(dist[v], dist[u] + w(u, v))</code>.</li>
                <li><strong>Routing Tables:</strong> Running Dijkstra from <strong>s</strong> generates its complete next-hop forwarding table for the entire network.</li>
            </ul>
        </div>
        """,
        unsafe_allow_html=True,
    )

    col_s, col_t = st.columns(2)
    nodes_all = list(G.nodes())
    with col_s:
        source_node = st.selectbox("Source Router (s):", nodes_all, index=0)
    with col_t:
        target_node = st.selectbox("Destination Router (t):", nodes_all, index=len(nodes_all) - 1)

    if source_node == target_node:
        st.info(f"Source and destination are both **{source_node}** (Total Latency: 0 ms, 0 hops).")
    elif nx.has_path(G, source_node, target_node):
        shortest_path = nx.dijkstra_path(G, source=source_node, target=target_node, weight="weight")
        shortest_dist = nx.dijkstra_path_length(G, source=source_node, target=target_node, weight="weight")
        path_edges = list(zip(shortest_path[:-1], shortest_path[1:]))

        r1, r2, r3 = st.columns(3)
        r1.metric("Minimum End-to-End Latency", f"{shortest_dist} ms")
        r2.metric("Hop Count", f"{len(path_edges)} hops")
        r3.metric("Optimal Route", " → ".join(shortest_path))

        col_sp_plot, col_sp_table = st.columns([1.45, 1.0])
        with col_sp_plot:
            sp_node_colors = []
            sp_node_borders = []
            for n in G.nodes():
                if n == source_node:
                    sp_node_colors.append("#FEF08A")
                    sp_node_borders.append("#CA8A04")
                elif n == target_node:
                    sp_node_colors.append("#BBF7D0")
                    sp_node_borders.append("#15803D")
                elif n in shortest_path:
                    sp_node_colors.append("#DBEAFE")
                    sp_node_borders.append("#2563EB")
                else:
                    sp_node_colors.append("#F1F5F9")
                    sp_node_borders.append("#94A3B8")

            fig3 = draw_network(
                G,
                highlight_edges=path_edges,
                highlight_color="#2563EB",
                node_colors=sp_node_colors,
                node_edge_colors=sp_node_borders,
                title=f"Lowest-Latency Route: {source_node} → {target_node} ({shortest_dist} ms)",
            )
            st.pyplot(fig3)
            plt.close(fig3)

        with col_sp_table:
            st.markdown(f"#### Routing Table from `{source_node}`")
            lengths, paths = nx.single_source_dijkstra(G, source=source_node, weight="weight")
            rt_rows = []
            for dest in nodes_all:
                if dest in lengths:
                    rt_rows.append(
                        {
                            "Destination": dest,
                            "Min Latency (ms)": lengths[dest],
                            "Next Hop": paths[dest][1] if len(paths[dest]) > 1 else "Local",
                            "Full Path": " → ".join(paths[dest]),
                        }
                    )
                else:
                    rt_rows.append(
                        {
                            "Destination": dest,
                            "Min Latency (ms)": "∞ (Unreachable)",
                            "Next Hop": "None",
                            "Full Path": "No Route",
                        }
                    )
            st.dataframe(pd.DataFrame(rt_rows), use_container_width=True, hide_index=True)
    else:
        st.error(
            f"❌ **Packet Dropped (Destination Unreachable):** No active path exists between **{source_node}** and **{target_node}**."
        )

# =========================================================
# TAB 4: Wireless Frequency Assignment (Graph Coloring)
# =========================================================
with tab4:
    st.subheader("Wireless Frequency & Channel Allocation (Graph Coloring)")
    st.markdown(
        """
        <div class="concept-box">
            <div class="concept-title">📘 Basic Concept: Proper Vertex Coloring & Chromatic Number χ(G)</div>
            When neighboring Wi-Fi Access Points or cellular towers transmit on the same frequency channel, <strong>co-channel interference</strong> degrades network speed.
            <ul>
                <li><strong>Conflict Graph Model:</strong> Each Access Point is a vertex, and an edge connects two Access Points whose signal coverage zones overlap.</li>
                <li><strong>Proper Coloring:</strong> Assigns a frequency channel (color) to each vertex so no two connected neighbors share the same channel, minimizing the total number of channels required—the <strong>chromatic number χ(G)</strong>.</li>
            </ul>
        </div>
        """,
        unsafe_allow_html=True,
    )

    coloring = nx.coloring.greedy_color(G, strategy="largest_first")
    num_channels = max(coloring.values()) + 1 if coloring else 0

    channel_palette = [
        ("Channel 1 (2.412 GHz)", "#BFDBFE", "#1D4ED8"),
        ("Channel 6 (2.437 GHz)", "#BBF7D0", "#15803D"),
        ("Channel 11 (2.462 GHz)", "#FDE68A", "#B45309"),
        ("Channel 36 (5.180 GHz)", "#DDD6FE", "#6D28D9"),
        ("Channel 40 (5.200 GHz)", "#FBCFE8", "#BE185D"),
        ("Channel 44 (5.220 GHz)", "#FED7AA", "#C2410C"),
    ]

    ch_col1, ch_col2 = st.columns([1.45, 1.0])
    with ch_col1:
        fill_colors = [
            channel_palette[coloring[n] % len(channel_palette)][1] for n in G.nodes()
        ]
        border_colors = [
            channel_palette[coloring[n] % len(channel_palette)][2] for n in G.nodes()
        ]
        fig4 = draw_network(
            G,
            node_colors=fill_colors,
            node_edge_colors=border_colors,
            title=f"Interference-Free Frequency Assignment ({num_channels} Non-Overlapping Channels Required)",
        )
        st.pyplot(fig4)
        plt.close(fig4)

    with ch_col2:
        st.metric("Minimum Channels Needed χ(G)", f"{num_channels} Channels")
        conflicts = sum(1 for u, v in G.edges() if coloring[u] == coloring[v])
        st.success(f"✅ **Adjacent Channel Conflicts:** {conflicts} (100% interference-free)")

        alloc_rows = [
            {
                "Access Point": n,
                "Neighbors": G.degree[n],
                "Assigned Frequency": channel_palette[coloring[n] % len(channel_palette)][0],
            }
            for n in G.nodes()
        ]
        st.dataframe(pd.DataFrame(alloc_rows), use_container_width=True, hide_index=True)

# =========================================================
# TAB 5: Graph Neural Networks (GNN) in Computer Networks
# =========================================================
with tab5:
    st.subheader("Graph Neural Networks (GNN) — AI-Driven Network Intelligence")
    st.markdown(
        """
        <div class="concept-box">
            <div class="concept-title">📘 Basic Concept: Neural Message Passing on Network Graphs</div>
            Classical algorithms (Dijkstra, Kruskal) assume fixed link weights, whereas real internet traffic changes dynamically. <strong>Graph Neural Networks (GNNs)</strong> apply deep learning directly to graph topologies so routers can predict congestion, delay, and failures across multi-hop neighborhoods.
            <ol>
                <li><strong>Node Feature Initialization:</strong> Each router starts with a local feature vector <strong>h<sub>v</sub><sup>(0)</sup></strong> (such as CPU load, queue length, and link latency).</li>
                <li><strong>Message Passing & Aggregation:</strong> In each layer <strong>k</strong>, every router collects feature messages from its direct neighbors <strong>N(v)</strong> and combines them using a permutation-invariant aggregator (mean, sum, or attention).</li>
                <li><strong>Embedding Update:</strong> A neural network layer with a non-linear activation updates <strong>h<sub>v</sub><sup>(k)</sup></strong>. Stacking <strong>K</strong> layers lets each router learn patterns from <strong>K hops away</strong>.</li>
            </ol>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.latex(
        r"h_v^{(k)} = \sigma\!\left( W^{(k)} \cdot \mathrm{AGG}\!\left(\left\{ h_u^{(k-1)} : u \in \mathcal{N}(v) \cup \{v\} \right\}\right) \right)"
    )

    app_c1, app_c2, app_c3 = st.columns(3)
    with app_c1:
        st.info(
            "**1. End-to-End Delay & Loss Forecasting**\n\n"
            "Models like *RouteNet* predict packet delay and jitter across unseen network topologies before congestion occurs."
        )
    with app_c2:
        st.info(
            "**2. Dynamic Traffic Engineering**\n\n"
            "GNNs combined with Reinforcement Learning adjust routing weights in real time to prevent cascading bottlenecks."
        )
    with app_c3:
        st.info(
            "**3. Anomaly & DDoS Detection**\n\n"
            "By comparing a router's traffic embedding against its neighbors, GNNs detect abnormal traffic spikes and cyberattacks."
        )

    st.markdown("#### 🔬 Interactive Simulation: Multi-Hop Congestion Risk Propagation")
    ctrl_c1, ctrl_c2 = st.columns(2)
    with ctrl_c1:
        gnn_layers = st.slider(
            "Message-Passing Layers (K-Hop Neighborhood Depth):",
            min_value=1,
            max_value=3,
            value=2,
            help="Each layer aggregates traffic state from neighbors 1 hop farther away.",
        )
    with ctrl_c2:
        gnn_agg = st.selectbox(
            "GNN Aggregation Architecture:",
            ["Mean Neighborhood Aggregation (GraphSAGE)", "Degree-Normalized (GCN)"],
        )

    h0_scores, hk_scores = run_gnn_message_passing(G, gnn_layers, gnn_agg)

    gnn_col1, gnn_col2 = st.columns([1.45, 1.0])
    with gnn_col1:
        gnn_fills = []
        gnn_borders = []
        for n in G.nodes():
            score = hk_scores.get(n, 0.0)
            if score >= 0.65:
                gnn_fills.append("#FECACA")
                gnn_borders.append("#DC2626")
            elif score >= 0.45:
                gnn_fills.append("#FEF08A")
                gnn_borders.append("#CA8A04")
            else:
                gnn_fills.append("#BBF7D0")
                gnn_borders.append("#15803D")

        fig5 = draw_network(
            G,
            node_colors=gnn_fills,
            node_edge_colors=gnn_borders,
            title=f"GNN Predicted Congestion Risk after {gnn_layers} Message-Passing Layer(s) (Red = High, Yellow = Moderate, Green = Low)",
        )
        st.pyplot(fig5)
        plt.close(fig5)

    with gnn_col2:
        st.markdown("#### Node Embedding Progression")
        gnn_rows = []
        for n in G.nodes():
            init_s = h0_scores[n]
            final_s = hk_scores[n]
            if final_s >= 0.65:
                status = "🔴 High Bottleneck Risk"
            elif final_s >= 0.45:
                status = "🟡 Moderate Load"
            else:
                status = "🟢 Healthy"
            gnn_rows.append(
                {
                    "Router": n,
                    "Local h(0)": f"{init_s:.3f}",
                    f"GNN h({gnn_layers})": f"{final_s:.3f}",
                    "Predicted State": status,
                }
            )
        gnn_df = pd.DataFrame(gnn_rows).sort_values(
            by=f"GNN h({gnn_layers})", ascending=False
        )
        st.dataframe(gnn_df, use_container_width=True, hide_index=True)

# END OF FILE
