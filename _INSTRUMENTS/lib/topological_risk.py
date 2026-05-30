"""Topological Risk Diagnostics — spectral graph analysis for holonic systems.

Implements the mathematical framework from the Topological Risk Diagnostics
whitepaper (docs/topological_risk_diagnostics_whitepaper.md): spectral Laplacian
analysis, comprehensive risk indices (OCI, BVI, Kirchhoff Index, SRI, SRC),
non-linear risk propagation PDE with Turing instability, Fisher-KPP front
propagation, replicator dynamics for organizational reconfiguration, and
optimal control for Enterprise Therapeutics.

All formulas follow the whitepaper exactly. Dependencies: networkx, numpy, scipy.
"""

from typing import Optional, Union

import networkx as nx
import numpy as np
from scipy import linalg


# ──────────────────────────────────────────────────────────────────────
# Section 2: Graph Construction
# ──────────────────────────────────────────────────────────────────────

def build_holon_graph(
    holon_ids: list,
    edges: Union[list, dict, None] = None,
) -> nx.Graph:
    """Build a NetworkX graph from holon identifiers and edge specifications.

    Constructs an undirected weighted graph suitable for spectral analysis
    as defined in Section 2 of the whitepaper. Edge weights represent the
    composite adjacency across communication, dependency, authority, and
    resource-flow modalities. The symmetrized adjacency A^(s) = ½(A + Aᵀ)
    ensures the Laplacian is positive semidefinite (Section 2.3).

    Parameters
    ----------
    holon_ids : list
        List of holon identifier strings to include as nodes.
    edges : list or dict, optional
        Edge specifications. Supported formats:

        - List of ``(u, v, weight)`` tuples (weighted edges)
        - List of ``(u, v)`` tuples (unweighted, weight defaults to 1.0)
        - Dict mapping ``(u, v)`` → ``{"weight": w, ...}`` (attribute dict)
        - Dict mapping ``(u, v)`` → ``float`` (weight shorthand)
        - ``None`` (empty graph)

    Returns
    -------
    nx.Graph
        Undirected weighted graph with ``weight`` edge attribute.

    Examples
    --------
    >>> G = build_holon_graph(
    ...     ["A", "B", "C"],
    ...     [("A", "B", 0.8), ("B", "C", 0.5)],
    ... )
    >>> G.number_of_nodes()
    3
    """
    G = nx.Graph()
    G.add_nodes_from(holon_ids)

    if edges is None:
        return G

    if isinstance(edges, list):
        for item in edges:
            if len(item) >= 3:
                u, v, w = item[0], item[1], item[2]
                G.add_edge(u, v, weight=float(w))
            elif len(item) == 2:
                u, v = item
                G.add_edge(u, v, weight=1.0)
    elif isinstance(edges, dict):
        for (u, v), attrs in edges.items():
            if isinstance(attrs, dict):
                edge_data = attrs.copy()
                edge_data.setdefault("weight", 1.0)
                G.add_edge(u, v, **edge_data)
            else:
                G.add_edge(u, v, weight=float(attrs))
    else:
        raise TypeError(f"Unsupported edges type: {type(edges)}")

    return G


# ──────────────────────────────────────────────────────────────────────
# Section 3: Spectral Graph Laplacian Analysis
# ──────────────────────────────────────────────────────────────────────

def compute_laplacian(G: nx.Graph) -> np.ndarray:
    r"""Compute the combinatorial Laplacian matrix :math:`\mathbf{L} = \mathbf{D} - \mathbf{A}`.

    From Section 2.3 of the whitepaper:

    .. math::

        \mathbf{A}^{(s)} = \tfrac{1}{2}(\mathbf{A} + \mathbf{A}^\top), \qquad
        \mathbf{L}^{(s)} = \mathbf{D}^{(s)} - \mathbf{A}^{(s)},

    where :math:`\mathbf{D}^{(s)}_{ii} = \sum_j A^{(s)}_{ij}`.

    Parameters
    ----------
    G : nx.Graph
        Input graph.

    Returns
    -------
    np.ndarray
        :math:`n \times n` Laplacian matrix in dense NumPy format.

    Raises
    ------
    ValueError
        If the graph has zero nodes.
    """
    n = G.number_of_nodes()
    if n == 0:
        raise ValueError("Graph is empty; cannot compute Laplacian.")
    return nx.laplacian_matrix(G).toarray()


def _spectral_decomposition(G: nx.Graph) -> tuple:
    """Compute full Laplacian eigendecomposition.

    Returns (eigenvalues, eigenvectors) sorted ascending, with the
    constant eigenvector u₁ = 𝟙/√n for λ₁ = 0.
    """
    L = compute_laplacian(G)
    eigenvalues, eigenvectors = linalg.eigh(L)
    return eigenvalues, eigenvectors


def compute_fiedler_value(G: nx.Graph) -> float:
    r"""Compute the algebraic connectivity (Fiedler value) :math:`\lambda_2`.

    From Section 3.2 of the whitepaper:

        The second eigenvalue :math:`\lambda_2` of the Laplacian quantifies
        the robustness of organizational cohesion. A high value indicates
        strong coupling across the organization; a low value signals
        incipient fragmentation.

    Parameters
    ----------
    G : nx.Graph
        Input graph.

    Returns
    -------
    float
        The second smallest eigenvalue of the Laplacian.

    Raises
    ------
    ValueError
        If the graph has fewer than 2 nodes.
    """
    n = G.number_of_nodes()
    if n < 2:
        raise ValueError(
            f"Graph has {n} node(s); need at least 2 for Fiedler value."
        )
    eigenvalues = _spectral_decomposition(G)[0]
    return float(eigenvalues[1])


def compute_fiedler_vector(G: nx.Graph) -> np.ndarray:
    r"""Compute the Fiedler vector :math:`\mathbf{u}_2`.

    From Section 3.3 of the whitepaper:

        The eigenvector :math:`\mathbf{u}_2` corresponding to :math:`\lambda_2`
        provides the optimal spectral bisection of the organizational graph.
        For each node :math:`i`, the sign of :math:`u_2(i)` assigns it to one
        of two clusters that minimizes the normalized cut conductance.

    Parameters
    ----------
    G : nx.Graph
        Input graph.

    Returns
    -------
    np.ndarray
        Length-:math:`n` Fiedler vector.

    Raises
    ------
    ValueError
        If the graph has fewer than 2 nodes.
    """
    n = G.number_of_nodes()
    if n < 2:
        raise ValueError(
            f"Graph has {n} node(s); need at least 2 for Fiedler vector."
        )
    eigenvalues, eigenvectors = _spectral_decomposition(G)
    return eigenvectors[:, 1].copy()


# ──────────────────────────────────────────────────────────────────────
# Section 3.2–3.6: Risk Indices
# ──────────────────────────────────────────────────────────────────────

def compute_oci(G: nx.Graph) -> float:
    r"""Organizational Cohesion Index (OCI).

    From Section 3.2 of the whitepaper:

    .. math::

        \operatorname{OCI}(\mathcal{G}) = \frac{\lambda_2}{\lambda_n} \in [0, 1]

    Normalized by the spectral radius :math:`\lambda_n` to enable
    cross-organizational comparison. Calibration thresholds:

    - ``OCI < 0.05`` → critical
    - ``0.05 ≤ OCI < 0.15`` → warning
    - ``OCI ≥ 0.15`` → healthy

    Parameters
    ----------
    G : nx.Graph
        Input graph.

    Returns
    -------
    float
        Cohesion index in [0, 1]. Returns 0.0 for a single node,
        NaN for an empty graph.
    """
    n = G.number_of_nodes()
    if n == 0:
        return float("nan")
    if n < 2:
        return 0.0

    eigenvalues = _spectral_decomposition(G)[0]
    lambda_2 = eigenvalues[1]
    lambda_n = eigenvalues[-1]

    if lambda_n < 1e-15:
        return 0.0
    return float(lambda_2 / lambda_n)


def compute_bvi(
    G: nx.Graph,
    node_id: Optional[str] = None,
) -> Union[float, dict]:
    r"""Bridge Vulnerability Index (BVI) from Fiedler vector analysis.

    From Section 3.3 of the whitepaper:

    .. math::

        \operatorname{BVI}(i) = \exp\left(-\frac{|u_2(i)|}{\sigma_u}\right) \in [0, 1]

    where :math:`\sigma_u` is the standard deviation of the Fiedler vector
    entries. Nodes with :math:`\operatorname{BVI}(i) > 0.7` are flagged as
    **critical bridges** — single points of failure whose removal induces
    maximal disruption to organizational connectivity.

    Parameters
    ----------
    G : nx.Graph
        Input graph.
    node_id : str, optional
        If provided, return BVI for this specific node.
        If ``None``, return a dict mapping all node IDs to BVI values.

    Returns
    -------
    float or dict
        BVI value(s) in [0, 1]. A single isolated node has BVI = 1.0
        (it is trivially its own bridge).
    """
    n = G.number_of_nodes()
    if n == 0:
        return float("nan") if node_id else {}

    if n < 2:
        if node_id is not None:
            return 1.0
        return {nid: 1.0 for nid in G.nodes()}

    fiedler = compute_fiedler_vector(G)
    sigma_u = float(np.std(fiedler))

    if sigma_u < 1e-15:
        bvi_values = {node: 1.0 for node in G.nodes()}
    else:
        bvi_values = {}
        for i, node in enumerate(G.nodes()):
            bvi_values[node] = float(np.exp(-abs(fiedler[i]) / sigma_u))

    if node_id is not None:
        return bvi_values.get(node_id, float("nan"))
    return bvi_values


def compute_kirchhoff_index(G: nx.Graph) -> float:
    r"""Kirchhoff Index (total effective resistance).

    From Section 3.4 of the whitepaper:

    .. math::

        K(\mathcal{G}) = n \sum_{k=2}^n \frac{1}{\lambda_k}

    where :math:`\lambda_2, \dots, \lambda_n` are the non-zero Laplacian
    eigenvalues. Originally developed for electrical networks [Klein & Randic,
    1993], the Kirchhoff index admits the interpretation of the *average
    information distance* — how many independent communication channels
    separate any two nodes.

    - **Low** :math:`K` → dense interconnectivity, high resilience.
    - **High** :math:`K` → structural sparsity, vulnerability to disruption.

    Parameters
    ----------
    G : nx.Graph
        Input graph.

    Returns
    -------
    float
        Kirchhoff index. Returns 0 for a single node,
        infinity for a fully disconnected graph.
    """
    n = G.number_of_nodes()
    if n == 0:
        return float("nan")
    if n < 2:
        return 0.0

    eigenvalues = _spectral_decomposition(G)[0]
    non_zero = eigenvalues[1:]  # skip λ₁ ≈ 0
    non_zero = non_zero[non_zero > 1e-10]

    if len(non_zero) == 0:
        return float("inf")

    return float(n * np.sum(1.0 / non_zero))


def compute_sri(G: nx.Graph) -> float:
    r"""Spectral Resilience Index (SRI).

    From Section 3.4 of the whitepaper:

    .. math::

        \operatorname{SRI}(\mathcal{G}) = \exp\left(-\frac{K(\mathcal{G})}{n^2}\right) \in [0, 1]

    where :math:`K` is the Kirchhoff index. The :math:`n^2` normalization
    accounts for worst-case path-graph scaling (:math:`K \sim n^2/3`).

    Parameters
    ----------
    G : nx.Graph
        Input graph.

    Returns
    -------
    float
        Resilience index in [0, 1] (higher = more resilient).
        Returns 1.0 for a single node.
    """
    n = G.number_of_nodes()
    if n == 0:
        return float("nan")
    if n < 2:
        return 1.0

    K = compute_kirchhoff_index(G)

    if np.isinf(K):
        return 0.0
    return float(np.exp(-K / (n * n)))


def compute_src(G: nx.Graph) -> dict:
    r"""Spectral Risk Centrality (SRC) for each node.

    From Section 3.6 of the whitepaper:

    .. math::

        \operatorname{SRC}(i) = \sum_{k=2}^n \frac{u_k(i)^2}{\lambda_k}

    This equals the *resistance centrality* of node :math:`i` [Brandes &
    Fleischer, 2005] — the diagonal of the Laplacian pseudoinverse
    :math:`\mathbf{L}^\dagger`. In organizational terms, SRC quantifies
    a node's contribution to global connectivity and its exposure to
    cascading perturbations. Nodes with high SRC are simultaneously
    critical and vulnerable — the "too big to fail" nodes.

    Parameters
    ----------
    G : nx.Graph
        Input graph.

    Returns
    -------
    dict
        Mapping ``{node_id: src_value}`` for each node.
    """
    n = G.number_of_nodes()
    if n == 0:
        return {}
    if n == 1:
        node = list(G.nodes())[0]
        return {node: 0.0}

    eigenvalues, eigenvectors = _spectral_decomposition(G)

    # SRC(i) = Σ_{k=2}^{n} u_k(i)² / λ_k  (diagonal of L†)
    src = np.zeros(n)
    for k in range(1, n):
        if eigenvalues[k] > 1e-10:
            src += (eigenvectors[:, k] ** 2) / eigenvalues[k]

    nodes = list(G.nodes())
    return {nodes[i]: float(src[i]) for i in range(n)}


# ──────────────────────────────────────────────────────────────────────
# Section 4.3: Turing Instability Threshold
# ──────────────────────────────────────────────────────────────────────

def turing_threshold(
    G: nx.Graph,
    diffusion_rate: float = 1.0,
    kappa: float = 1.0,
    theta_c: float = 0.5,
) -> float:
    r"""Turing instability threshold :math:`\beta_c` for risk pattern formation.

    From Section 4.3 of the whitepaper:

    .. math::

        \beta_c = \frac{\alpha \lambda_2}{g'(0)},
        \qquad
        g'(0) = \frac{\kappa e^{\kappa \theta_c}}{(1 + e^{\kappa \theta_c})^2}

    where :math:`\alpha` is the risk dissipation coefficient, :math:`\lambda_2`
    is the algebraic connectivity, :math:`\kappa` is the sigmoid slope, and
    :math:`\theta_c` is the risk threshold.

    When :math:`\beta > \beta_c`, the homogeneous zero-risk state undergoes
    a **Turing instability**: risk localizes onto the nodal partition defined
    by the Fiedler vector (Section 4.3, Equation 4.8).

    Parameters
    ----------
    G : nx.Graph
        Input graph (provides :math:`\lambda_2`).
    diffusion_rate : float
        Risk dissipation coefficient :math:`\alpha \geq 0`.
    kappa : float
        Sigmoid slope parameter :math:`\kappa > 0`.
    theta_c : float
        Risk threshold :math:`\theta_c` (sigmoid midpoint).

    Returns
    -------
    float
        Critical amplification coefficient :math:`\beta_c`.
        Returns ``inf`` for graphs with :math:`n < 2` (no instability possible).
    """
    n = G.number_of_nodes()
    if n < 2:
        return float("inf")

    lambda_2 = compute_fiedler_value(G)
    if lambda_2 <= 1e-15:
        # Disconnected graph: λ₂ = 0 → any amplification triggers instability
        return 0.0

    # g'(0) = κ·e^(κ·θ_c) / (1 + e^(κ·θ_c))²
    exp_term = np.exp(kappa * theta_c)
    g_prime_0 = kappa * exp_term / ((1.0 + exp_term) ** 2)

    if g_prime_0 <= 1e-15:
        return float("inf")

    return float(diffusion_rate * lambda_2 / g_prime_0)


# ──────────────────────────────────────────────────────────────────────
# Section 4.5: Fisher-KPP Front Propagation
# ──────────────────────────────────────────────────────────────────────

def fisher_kpp(D: float, r: float) -> float:
    r"""Fisher-KPP wave speed for risk front propagation.

    From Section 4.5 of the whitepaper:

    .. math::

        c \approx 2 \sqrt{D \, r}

    where :math:`D` is the effective diffusivity derived from the Laplacian
    and :math:`r` is the net growth rate from the non-linearity. This is
    the minimal asymptotic wave speed for the Fisher-KPP equation:

    .. math::

        \frac{\partial \theta}{\partial t} = D \nabla^2 \theta
        + r \theta (1 - \theta)(\theta - \theta_c)

    Parameters
    ----------
    D : float
        Effective diffusivity :math:`D \geq 0`.
    r : float
        Net growth rate :math:`r \geq 0`.

    Returns
    -------
    float
        Front propagation speed :math:`c`.

    Raises
    ------
    ValueError
        If either argument is negative.
    """
    if D < 0:
        raise ValueError(f"Diffusivity D must be non-negative, got {D}")
    if r < 0:
        raise ValueError(f"Growth rate r must be non-negative, got {r}")
    return float(2.0 * np.sqrt(D * r))


# ──────────────────────────────────────────────────────────────────────
# Section 5.3: Replicator Dynamics
# ──────────────────────────────────────────────────────────────────────

def replicator_dynamics(
    fitness: np.ndarray,
    population: np.ndarray,
    dt: float = 0.01,
) -> np.ndarray:
    r"""One step of the replicator equation.

    From Section 5.3 of the whitepaper:

    .. math::

        \frac{dx_i}{dt} = x_i \left[ f_i - \bar{f} \right],
        \qquad
        \bar{f} = \sum_j x_j f_j,

    where :math:`\mathbf{x}` is the population state on the simplex
    :math:`\Delta^m` and :math:`\mathbf{f} = \mathbf{P} \mathbf{x}` is
    the vector of expected payoffs. In vector form:

    .. math::

        \frac{d\mathbf{x}}{dt} = \operatorname{diag}(\mathbf{x})
        \left( \mathbf{P} \mathbf{x} - (\mathbf{x}^\top \mathbf{P} \mathbf{x}) \mathbf{1} \right).

    The simplex :math:`\Delta^m` is invariant under the dynamics, and
    the Kullback–Leibler divergence serves as a local Lyapunov function
    near interior ESS equilibria.

    Parameters
    ----------
    fitness : np.ndarray
        Either (a) a full payoff matrix :math:`\mathbf{P}` of shape ``(m, m)``,
        or (b) the expected payoff vector :math:`\mathbf{f}` of length ``m``.
    population : np.ndarray
        Current population state :math:`\mathbf{x}`, length ``m``, must
        sum to 1.0.
    dt : float
        Integration time step.

    Returns
    -------
    np.ndarray
        Updated population state :math:`\mathbf{x}(t+dt)`, length ``m``,
        projected onto the simplex.

    Raises
    ------
    ValueError
        If the population vector does not sum to 1.
    """
    x = np.asarray(population, dtype=float)
    if not np.allclose(x.sum(), 1.0, atol=1e-6):
        raise ValueError(
            f"Population vector must sum to 1, got sum={x.sum():.6f}"
        )

    fitness = np.asarray(fitness, dtype=float)

    # Expected payoff per strategy: f = P·x, or already a vector
    if fitness.ndim == 2:
        f = fitness @ x
    else:
        f = fitness

    # Mean population payoff: f̄ = x·f
    f_bar = float(x @ f)

    # Replicator differential: dx/dt = x * (f - f̄)
    dx = x * (f - f_bar)

    # Euler step
    x_new = x + dt * dx

    # Project onto the simplex (handle numerical drift)
    x_new = np.clip(x_new, 0.0, 1.0)
    total = x_new.sum()
    if total > 1e-15:
        x_new = x_new / total
    else:
        # Degenerate: equal distribution
        x_new = np.ones_like(x_new) / len(x_new)

    return x_new


# ──────────────────────────────────────────────────────────────────────
# Section 5.4: Enterprise Therapeutics — Optimal Control
# ──────────────────────────────────────────────────────────────────────

def optimal_control(
    G: nx.Graph,
    target_state: dict,
    horizon: int = 10,
    Q: Optional[np.ndarray] = None,
    R: Optional[np.ndarray] = None,
) -> list:
    r"""Compute optimal intervention sequence (LQR approximation).

    From Section 5.4 of the whitepaper:

        **Enterprise Therapeutics** is the optimal control problem of steering
        the organizational replicator dynamics from an observed state to a
        target Nash equilibrium :math:`\mathbf{x}^*` that maximizes the global
        payoff.

    This implementation uses a discrete-time Linear-Quadratic Regulator (LQR)
    approximation. The replicator dynamics are linearized around the target
    equilibrium :math:`\mathbf{x}^*`, and the optimal control solves:

    .. math::

        \min_{\mathbf{u}(\cdot)} \sum_{t=0}^{T-1}
        \left[ (\mathbf{x}_t - \mathbf{x}^*)^\top \mathbf{Q}
        (\mathbf{x}_t - \mathbf{x}^*) + \mathbf{u}_t^\top \mathbf{R}
        \mathbf{u}_t \right]

    subject to :math:`\mathbf{x}_{t+1} = \mathbf{A} \mathbf{x}_t + \mathbf{B} \mathbf{u}_t`,
    via the discrete algebraic Riccati equation.

    Parameters
    ----------
    G : nx.Graph
        Organizational graph (used to contextualize the control problem).
    target_state : dict
        Target Nash equilibrium :math:`\mathbf{x}^*` as
        ``{strategy_name: fraction}``.
    horizon : int
        Number of discrete time steps in the planning horizon.
    Q : np.ndarray, optional
        State deviation cost matrix (``m × m``). Default: identity.
    R : np.ndarray, optional
        Control effort cost matrix (``m × m``). Default: identity.

    Returns
    -------
    list of dict
        Sequence of control interventions, one per time step. Each entry is
        ``{strategy_name: control_value}`` representing the recommended
        adjustment to each strategy's payoff.
    """
    strategies = list(target_state.keys())
    m = len(strategies)
    x_star = np.array([target_state[s] for s in strategies], dtype=float)

    # Default cost matrices
    if Q is None:
        Q = np.eye(m)
    if R is None:
        R = np.eye(m) * 0.1  # lower control cost to allow intervention

    # Linearize replicator dynamics around x*:
    #   A = ∂F/∂x at x*  where F(x) = x*(P·x - xᵀ·P·x)
    # Near equilibrium, the Jacobian is approximately the identity
    # (replicator dynamics have zero eigenvalue along the simplex).
    A = np.eye(m)

    # Control input matrix B: controls directly modify strategy payoffs.
    # The magnitude 0.1 scales the control input to a reasonable fraction
    # of the state space per step.
    B = np.eye(m) * 0.1

    # Solve the discrete-time algebraic Riccati equation (DARE):
    #   S = Aᵀ S A - Aᵀ S B (R + Bᵀ S B)⁻¹ Bᵀ S A + Q
    S = Q.copy()
    for _ in range(200):
        BtSB = B.T @ S @ B
        # Regularize if singular
        try:
            inv_term = linalg.inv(R + BtSB)
        except linalg.LinAlgError:
            inv_term = linalg.inv(R + BtSB + 1e-8 * np.eye(m))
        S_next = A.T @ S @ A - A.T @ S @ B @ inv_term @ B.T @ S @ A + Q
        if np.max(np.abs(S_next - S)) < 1e-8:
            break
        S = S_next

    # Optimal gain matrix: K = -(R + Bᵀ S B)⁻¹ Bᵀ S A
    try:
        K = -linalg.inv(R + B.T @ S @ B) @ B.T @ S @ A
    except linalg.LinAlgError:
        K = -linalg.inv(R + B.T @ S @ B + 1e-8 * np.eye(m)) @ B.T @ S @ A

    # Start from a perturbed state near the target (simulating the
    # diagnostically assessed configuration needing correction).
    np.random.seed(42)
    x = x_star.copy()
    perturbation = 0.15 * np.random.randn(m)
    x = x + perturbation
    x = np.clip(x, 0.01, 0.99)
    x = x / x.sum()

    # Simulate forward with LQR feedback
    sequence = []
    for _ in range(horizon):
        # Control law: u = K · (x - x*)
        u = K @ (x - x_star)
        controls = {strategies[i]: float(u[i]) for i in range(m)}
        sequence.append(controls)

        # Apply control and step: x ← A·x + B·u
        x = A @ x + B @ u
        x = np.clip(x, 0.01, 0.99)
        x = x / x.sum()

    return sequence


# ──────────────────────────────────────────────────────────────────────
# Section 6.2 Stage 3: Risk Projection via Non-Linear PDE
# ──────────────────────────────────────────────────────────────────────

def _sigmoid(theta: np.ndarray, kappa: float = 1.0, theta_c: float = 0.5) -> np.ndarray:
    r"""Centered sigmoidal response function (Whitepaper Section 4.2).

    .. math::

        g(\theta) = \frac{1}{1 + e^{-\kappa(\theta - \theta_c)}}
        - \frac{1}{1 + e^{\kappa \theta_c}}

    The subtraction centers :math:`g(0) = 0` while preserving the
    sigmoidal shape.
    """
    return 1.0 / (1.0 + np.exp(-kappa * (theta - theta_c))) \
        - 1.0 / (1.0 + np.exp(kappa * theta_c))


def compute_risk_heatmap(G: nx.Graph, holon_ids: list) -> dict:
    """Compute risk scores for each holon node.

    Combines Spectral Risk Centrality (SRC) and Bridge Vulnerability
    Index (BVI) into a unified risk heatmap for the organizational graph.

    Parameters
    ----------
    G : nx.Graph
        Input graph.
    holon_ids : list
        List of holon IDs to include in the heatmap (typically all nodes).

    Returns
    -------
    dict
        Nested dict keyed by holon ID, each containing:

        - ``src``: Spectral Risk Centrality value
        - ``bvi``: Bridge Vulnerability Index
        - ``src_quantile``: Quantile rank of SRC (0.0–1.0)
        - ``bvi_quantile``: Quantile rank of BVI (0.0–1.0)
        - ``combined``: Equally weighted composite risk score (clamped to [0, 1])
    """
    src = compute_src(G)
    bvi = compute_bvi(G)

    src_values = np.array(list(src.values()))
    bvi_values = np.array(list(bvi.values()))

    def quantile_rank(values: np.ndarray) -> dict:
        """Compute quantile rank for each entry."""
        n = len(values)
        if n == 0:
            return {}
        # Use empirical CDF: rank / (n - 1) or similar
        sorted_idx = np.argsort(values)
        ranks = np.zeros(n)
        for i, idx in enumerate(sorted_idx):
            ranks[idx] = i / (n - 1) if n > 1 else 0.5
        return dict(zip(src.keys(), ranks))

    src_quantiles = quantile_rank(src_values)
    bvi_quantiles = quantile_rank(bvi_values)

    heatmap = {}
    for node in G.nodes():
        if node not in holon_ids:
            continue
        s = src.get(node, 0.0)
        b = bvi.get(node, 0.0)
        heatmap[node] = {
            "src": s,
            "bvi": b,
            "src_quantile": float(src_quantiles.get(node, 0.0)),
            "bvi_quantile": float(bvi_quantiles.get(node, 0.0)),
            "combined": float(np.clip(0.5 * s + 0.5 * b, 0.0, 1.0)),
        }

    return heatmap


def compute_risk_pde(
    G: nx.Graph,
    initial_conditions: dict,
    T: float = 10.0,
    alpha: float = 1.0,
    beta: float = 0.0,
    dt: float = 0.01,
    kappa: float = 1.0,
    theta_c: float = 0.5,
) -> dict:
    r"""Simulate risk diffusion PDE on the graph.

    From Section 4.1 of the whitepaper:

    .. math::

        \frac{d\boldsymbol{\theta}}{dt} = -\alpha \mathbf{L} \boldsymbol{\theta}
        + \beta \mathbf{f}(\boldsymbol{\theta}) + \gamma \boldsymbol{\eta}(t)

    where :math:`\alpha` controls Laplacian dissipation, :math:`\beta` controls
    non-linear amplification via the sigmoidal :math:`\mathbf{f}`, and
    :math:`\boldsymbol{\eta}` is additive noise (omitted here for
    deterministic integration).

    Uses explicit forward Euler integration with Laplacian diffusion
    and sigmoidal reaction terms.

    Parameters
    ----------
    G : nx.Graph
        Input graph (determines Laplacian structure).
    initial_conditions : dict
        Mapping ``{node_id: initial_risk}`` for each node. Missing nodes
        default to 0.0.
    T : float
        Total integration time.
    alpha : float
        Risk dissipation (diffusion) coefficient :math:`\alpha \geq 0`.
    beta : float
        Risk amplification coefficient :math:`\beta \geq 0`.
    dt : float
        Integration time step.
    kappa : float
        Sigmoid slope :math:`\kappa > 0`.
    theta_c : float
        Sigmoid threshold :math:`\theta_c`.

    Returns
    -------
    dict
        Mapping ``{time: {node_id: risk}}`` with snapshots at each
        time step. Includes ``t=0`` (initial conditions).
    """
    n = G.number_of_nodes()
    if n == 0:
        return {}

    L = compute_laplacian(G)
    nodes = list(G.nodes())

    # Build initial state vector
    theta = np.zeros(n)
    for i, node in enumerate(nodes):
        theta[i] = initial_conditions.get(node, 0.0)

    # Integration via forward Euler
    num_steps = int(T / dt)

    result: dict = {}
    # Record initial state
    result[0.0] = {node: float(theta[i]) for i, node in enumerate(nodes)}

    for step in range(1, num_steps + 1):
        # Diffusion term: -α·L·θ
        diffusion = -alpha * (L @ theta)

        # Reaction term: β·f(θ)
        if beta > 0:
            reaction = beta * _sigmoid(theta, kappa=kappa, theta_c=theta_c)
        else:
            reaction = 0.0

        theta = theta + dt * (diffusion + reaction)
        theta = np.clip(theta, 0.0, 1.0)

        current_time = round(step * dt, 6)
        result[current_time] = {node: float(theta[i]) for i, node in enumerate(nodes)}

    return result
