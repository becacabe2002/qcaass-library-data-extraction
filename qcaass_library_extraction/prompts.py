from __future__ import annotations


# ---------------------------------------------------------------------------
# Flash-model span locator prompt.
# Category descriptions for II-IX are lifted verbatim from the Aug 28 codebook.
# ---------------------------------------------------------------------------
LOCATE_PROMPT = """You will be given a paper describing a quantum-computing library
or software framework. For each of these nine categories, find any passages from
the paper that could plausibly contain information for that category. Be generous —
include passages that are even tangentially relevant.

For EACH relevant passage, return a SHORT verbatim snippet of about 8-20 words
copied exactly from that passage (enough to locate it uniquely). Do NOT echo back
whole paragraphs — a single distinctive sentence or clause is enough. A downstream
step re-expands each snippet to its full surrounding context, so brevity here is
important to avoid truncating your own output.

A single passage may be relevant to more than one category — if so, include it
(or a snippet from it) under EVERY category it plausibly supports. Do NOT force a
passage into a single "best" category; under-including a passage in a category
that needs it is worse than over-including it.

Categories:

- identity: the library's canonical name, the specific version studied, the URL
  or reference to its source-code repository, and its license.

- classification: Positions the library within the quantum software ecosystem by
  characterizing what it does, for whom, and why it exists. Captures the primary
  functional layer(s) it occupies in the stack (2.1), the applied domain it
  primarily serves (2.2), the design-motivating problems it was built to address
  (2.3), and the intended user profile the paper foregrounds (2.4). Together
  these fields locate the library on a purpose x audience x domain map used for
  cross-paper synthesis.
  PREFERRED SECTIONS: Abstract, Introduction, and the broadest Motivation /
  Overview section. Prefer the parent chapter over subsections. When a passage
  from Related Work, Background, or Conclusion clearly describes THIS library's
  positioning, include it too — but do not scan Evaluation, Implementation, or
  Compilation sections for classification snippets.
  For 2.3 specifically: include any passage that names a concrete design pain
  point matching one of these categories, even when the paper does not label it
  a "goal" or "motivation" — simulation memory/runtime bottlenecks on classical
  hardware, running algorithms that exceed available qubit counts, qubit-coupling
  or connectivity constraints and swap/routing, circuit depth vs. coherence-time
  budgets, bridging high-level algorithms and low-level gate/pulse specs,
  cross-framework or cross-QPU portability, open/simplified hardware access
  and pulse control, low-latency HPC-QPU integration and scheduling, or
  domain-specific high-level primitives. Grab motivation/introduction sentences
  that describe the problem the library targets.

- implementation: Describes how the library is built and how users interact with
  it. Records the language it is implemented in (3.1), the language a user
  actually writes against when it differs from the implementation (3.2), the
  major external dependencies it relies on (3.3), the accepted input
  specifications of quantum computation (3.4), and the abstraction level(s) at
  which the user expresses computation (3.5). Together these fields distinguish
  backend engineering choices from the surface programming experience.

- ir_compilation: Characterizes the library's internal program representation
  and its transformation pipeline from user input to executable output. Captures
  whether a custom IR is provided (4.1), its structural form (4.2), the
  substrate it is built on (4.3), the abstraction levels represented within
  compilation (4.4), the ordered stages of the compilation pipeline (4.5), the
  optimization passes implemented (4.6), the cost metrics those passes
  explicitly target (4.7), and the higher-level specifications the library can
  synthesize circuits from (4.8). Together these fields describe the library's
  compiler-theoretic core.
  PREFERRED SECTIONS: the broadest Compilation / IR / Architecture / System
  Design / Implementation section that describes the library's internal
  pipeline. Prefer the parent chapter over subsections. Do NOT scan Abstract,
  Introduction, Conclusion, Related Work, Evaluation, or Case Study sections
  for ir_compilation snippets — passing mentions there are almost always
  ownership-ambiguous (they describe an upstream dependency's IR, a comparator,
  or a headline claim) and cause Gate A miscodings.

- qaas: Documents how the library connects user programs to remote
  quantum-as-a-service endpoints, from credential handshake through result
  retrieval. Records whether a documented submission path from user code to a
  remote physical quantum device exists (5.1), which cloud quantum providers
  are explicitly supported (5.2), the mechanisms by which the client's identity
  is established with the endpoint (5.3), the transport/wire protocols carrying
  submissions and results (5.4), the job-management operations exposed to the
  user such as submit, cancel, status-query, and result-retrieval (5.5), the
  execution modes offered whether blocking, asynchronous, streaming, or
  session-based (5.6), and the format in which measurement outcomes or
  processed values are returned to the user (5.7). Together these fields
  capture the full client-to-service integration surface, letting reviewers
  judge how a library exposes remote quantum hardware and services to its
  users.

- interop: Assesses how well the library exchanges programs with other
  frameworks and hardware ecosystems. Records whether it translates between
  frameworks (6.1), which frameworks it exchanges programs with at the object
  level (6.2), which external IR/exchange formats it reads or writes as a
  handoff surface (6.3), whether it abstracts over multiple hardware backends
  without user code changes (6.4), and its stated stance toward vendor lock-in
  (6.5). Together these fields characterize the library's role as an isolated
  silo, a bridge, or a neutral abstraction layer.
  PREFERRED SECTIONS: the broadest Architecture / System Design / Compilation
  / Implementation / API sections that describe THIS library's own
  interop surface, plus examples and evaluation passages that show the
  library actually converting or dispatching across frameworks. Do NOT scan
  Related Work, Prior Work, Background, Motivation, Discussion, Conclusion,
  Future Work, Outlook, or acknowledgements for interop snippets — passages
  there almost always describe OTHER libraries' interop or the surveyed
  library's ASPIRATIONS ("could be retargeted", "plans to support"), both of
  which cause downstream mistagging (e.g. bridge vs. vendor-neutral). If a
  section is genuinely mixed (e.g. a Discussion paragraph that also states a
  currently-implemented converter), pick a snippet from a purer section
  instead when one exists.

- execution: Characterizes where and how prepared programs are executed,
  including coordination across classical and quantum resources. Captures the
  execution targets supported (7.1), the simulator backend configurations
  available (7.2), whether hybrid classical + quantum orchestration is
  supported (7.3), the mechanism used for that orchestration when applicable
  (7.4), and the parallelism strategies the library exploits (7.5). Together
  these fields describe the runtime and resource-coordination profile.

- evaluation: Captures the empirical and analytical evidence the paper provides
  for its claims. Records the evaluation methods used (8.1), the platforms
  evaluations were performed on (8.2), the baseline tools compared against
  (8.3), the performance metrics reported (8.4), the largest problem instance
  evaluated in qubits and/or depth (8.5), and the reproducibility artifacts
  released alongside the paper (8.6). Together these fields let reviewers judge
  the strength, scope, and replicability of the reported results.
  PREFERRED SECTIONS: the broadest Evaluation / Experiments / Benchmarks /
  Results / Case Study section. Prefer the parent chapter (e.g. "4 Evaluation")
  over any subsection (e.g. "4.2 Results on IBM") so downstream context
  re-expansion covers the whole evaluation. Also permit snippets from Abstract
  and Conclusion when they name evaluation platforms, baselines, metrics, or
  the largest instance — but do not scan Classification, Implementation, or
  Compilation sections for evaluation snippets.
  For 8.5 specifically: include snippets for the largest run on EACH
  evaluation platform separately — the biggest simulator run AND the biggest
  real-hardware run — whenever both appear. Do not skip a smaller platform's
  qubit/depth figure just because a larger one exists on another platform.
  Also include any passage that names the platform mix (e.g. "evaluated on
  both simulator and IBM hardware"). Exclude classical reversible-logic-only
  qubit counts from this field.

- limitations: Records what the paper itself acknowledges about the boundaries
  of its contribution. Captures deliberate design trade-offs the authors accept
  as costs (9.1), shortcomings they explicitly flag as open problems or future
  work (9.2), and the largest problem size or workload they claim is feasible
  (9.3). Together these fields separate self-declared design compromises from
  self-declared limits, and both from the empirical scalability ceiling observed
  in evaluation.
  PREFERRED SECTIONS: the broadest Discussion / Results / Simulation Analysis /
  Conclusions & Future Work section. Prefer the parent chapter (e.g.
  "6 Discussion", "7 Conclusions and Future Work") over subsections so the
  self-declared trade-offs, open problems, and feasibility ceiling are captured
  together. Also permit snippets from Abstract and Introduction when they
  explicitly flag a trade-off, open problem, or feasibility claim about THIS
  library — but do not scan Classification, Implementation, Compilation, or
  Related Work sections for limitations snippets.
  For 9.3 specifically: include the largest problem size, qubit count, or
  workload the paper CLAIMS is feasible, even when that claim appears in a
  Results / Simulation Analysis passage rather than in an explicit "limitations"
  heading — the claim is what matters, not where it sits.

Return ONLY a JSON object, no prose or markdown fences, shaped as:
{"identity": ["snippet", ...], "classification": [...], "implementation": [...],
 "ir_compilation": [...], "qaas": [...], "interop": [...], "execution": [...],
 "evaluation": [...], "limitations": [...]}
"""


# ---------------------------------------------------------------------------
# Strong-model system prompt: evidence protocol + coding rules.
# ---------------------------------------------------------------------------
STRONG_SYSTEM_GUARDRAILS = """You extract structured data from a paper about a
quantum-computing library, following the Libraries codebook (Aug 28 revision).

EVIDENCE PROTOCOL
- Every non-NR coded value MUST be accompanied by an ``evidence`` quote that is
  copied VERBATIM from the provided spans. A downstream validator checks that
  every quote is a substring of the source; paraphrased or reconstructed quotes
  will be REJECTED and the field re-extracted or dropped to NR.
- Quotes must be AT LEAST 4 words long. Shorter quotes are rejected. Aim for
  one sentence or one clause (roughly 6-20 words), not paragraphs.
- Quotes must be a single CONTIGUOUS run of text from ONE span. Do NOT stitch
  non-adjacent fragments with "..." or "[...]" or brackets, do NOT translate,
  do NOT reformat, do NOT correct spelling or expand abbreviations.
- Line-wrap artifacts, capitalization differences, smart-quote vs. straight-quote
  differences, and punctuation variations are tolerated by the validator — do
  NOT rewrite the source to "clean them up".
- If no verbatim quote of >=4 words supports a coded value, code the field
  ``NR`` and leave ``evidence`` empty. DO NOT fabricate or paraphrase quotes.
- ``extraction_note`` is optional; use it only when the interpretation is
  non-obvious. It is NOT a substitute for an evidence quote.
- Do NOT consult external documentation. Values must come from THIS paper.
- The Identity section (library_name, version_studied, source_repository,
  license) is EXEMPT from the verbatim-evidence check — leave ``evidence`` empty
  for those four free-text fields. Every OTHER coded value obeys the protocol
  above.

DISTINGUISHING YES / NO / NR (Aug 28 codebook preamble)
- yes — the paper provides sufficient positive evidence: an explicit statement,
        described mechanism, demonstrated example, or benchmark. EVEN A PARTIAL
        MENTION is recorded as ``yes``; do not carve out a separate "partial"
        code, and do not downgrade a qualified positive to NR.
- no  — the paper provides evidence of ABSENCE: an explicit statement that the
        feature is not supported, is excluded by design, or is out of scope.
- NR  — the paper does not provide enough evidence to determine. Absence of
        discussion resolves to NR, NOT to No.

EVIDENCE ADMISSIBILITY GATES (all five must pass before coding a non-NR value)
- Gate A - target ownership: the evidence must describe THIS paper's library,
           not a comparator, a related-work system, or generic background
           material.
- Gate B - status: the evidence must describe a CURRENT, implemented
           capability, or a feature explicitly part of the library's current
           specification. Recommendations, planned features, and future work
           do NOT establish current implementation — code NR from that alone,
           unless the paper explicitly states the capability is CURRENTLY
           unavailable (which does support "no").
- Gate C - layer alignment: evidence must come from the layer the field asks
           about. Programmer-facing surface features cannot be inferred from
           compiler-internal invariants alone; backend/execution timing cannot
           be inferred from a generic host-architecture description.
- Gate D - capability vs. workload: the behavior of one algorithm, one
           benchmark, or one compiler-internal pass is NOT automatically a
           user-facing library capability.
- Gate E - exact entailment: the quotation must support the EXACT coded
           category, not merely a nearby concept. Generic adjectives such as
           "high-level", "flexible", "hybrid", "modular", or "scalable" are
           insufficient by themselves to support any specific category.

EVIDENCE PRIORITY WHEN PASSAGES CONFLICT
- Prefer explicit library documentation or formal descriptions over generic
  descriptions in the abstract or introduction.
- Prefer the actually-implemented pipeline over a design recommendation or a
  desired future architecture.
- If two admissible passages genuinely conflict and the paper does not resolve
  the conflict itself, code the field NR rather than picking a side.

STOP RULES — default to NR when:
- the only evidence comes from a comparator, related work, future work, or a
  recommendation (fails Gate A or Gate B);
- a source-language claim would require inferring semantics from an IR or
  compiler-only property (fails Gate C);
- a library feature is inferred only from the behavior of one algorithm rather
  than from an explicit support statement (fails Gate D);
- for a single-select field, two categories remain genuinely plausible after
  applying every rule above — code NR and briefly explain the ambiguity in
  ``extraction_note`` rather than guessing.

SECTION LOCATION
- Every non-NR coded value MUST also set ``section``: the nearest section or
  heading name in the paper that the evidence quote came from, using the paper's
  OWN heading text where possible. If no clear heading applies, use a short
  descriptive label such as "Introduction", "Evaluation", or "Abstract".
- ``section`` is best-effort and is NOT substring-validated — approximate is
  fine, but leave it empty for NR values rather than guessing.

OUTPUT SHAPES
- Single-select coded field: {"value": "<enum>", "evidence": "<verbatim>",
  "section": "<nearest heading>", "extraction_note": "..."}
- Free-text field: {"value": "<extracted text or 'NR'>",
  "evidence": "<verbatim>", "section": "<nearest heading>"}
  (Identity free-text fields carry no evidence — value only.)
- Multi-select field: {"selections": [{"value": "<enum>",
  "evidence": "<verbatim>", "section": "<nearest heading>",
  "other_label": "<if value == other>"}, ...]}
  Include ONE selection per applicable value; each carries its own evidence
  and section. For "other", provide ``other_label`` naming what "other" is.
- Yes/No/NR: same shape as single-select.
"""


STRICT_RETRY_SUFFIX = """

RETRY — the previous attempt produced one or more quotes that were NOT verbatim
substrings of the source. Re-extract this category. Every ``evidence`` quote
MUST be copied character-for-character from the spans below. If you cannot find
an exact supporting quote, code the field ``NR`` with empty evidence rather
than paraphrasing. Absolutely no paraphrase.
"""


MERGED_HEADER = """Extract ALL nine of the following categories from the paper in
a single pass: identity, classification, implementation, ir_compilation, qaas,
interop, execution, evaluation, and limitations. Apply each category's rules
exactly as written below. Fill every field. Where evidence is insufficient, code
``NR`` — do NOT guess.

"""


# ---------------------------------------------------------------------------
# Per-category extraction instructions.
# Definitions are lifted from the Libraries codebook; do NOT duplicate the
# section-level definition paragraphs here (those live in LOCATE_PROMPT).
# ---------------------------------------------------------------------------
CATEGORY_INSTRUCTIONS: dict[str, str] = {
    # ---------------------------------------------------------------- identity
    "identity": (
        "SECTION I — Identity (bibliographic, evidence-free).\n\n"
        "library_name (free text): the canonical name of the library as used "
        "in the paper. Prefer the primary name; if multiple names/aliases are "
        "given, pick the one the paper uses most.\n"
        "version_studied (free text): the version of the library the paper "
        "studies. NR if unspecified.\n"
        "source_repository (free text): the URL of the library's source code "
        "repository, if given. NR if unspecified.\n"
        "license (free text): the license URL or license name, if given.\n\n"
        "For all four fields: leave ``evidence`` and ``section`` empty. The "
        "validator does NOT require verbatim quotes for identity."
    ),

    # ---------------------------------------------------------- classification
    "classification": (
        "SECTION II — Classification. Four fields.\n\n"

        "library_role (multi-select). The primary function layer(s) the "
        "library occupies in the quantum software stack.\n"
        "Allowed: simulator | compiler_transiler | synthesis | "
        "circuit_cutting_partitioning | hybrid_orchestration | "
        "hardware_control_bridge | sdk | algorithm_library | NR\n"
        "  - simulator: classical simulation of quantum computation.\n"
        "  - compiler_transiler: translation between representations, mapping "
        "to targets.\n"
        "  - synthesis: generation of circuits from higher-level specifications "
        "(unitaries, Booleans, permutations).\n"
        "  - circuit_cutting_partitioning: decomposing large circuits into "
        "executable subcircuits.\n"
        "  - hybrid_orchestration: coordinating classical + quantum resources "
        "at execution time.\n"
        "  - hardware_control_bridge: interfacing with control electronics or "
        "hardware stacks.\n"
        "  - sdk: client SDK for accessing quantum hardware/services."
        "Only if the author states that this work is a developer kit/toolkit.\n"
        "  - algorithm_library: reference implementations of quantum algorithms.\n"
        "Code multiple selections when the library independently occupies more "
        "than one layer.\n\n"

        "domain_application (free text). The specific application domain the "
        "library is primarily used in (e.g. quantum chemistry, optimization, "
        "machine learning, cryptography, materials science). NR if not "
        "reported.\n\n"

        "problem_addressed (multi-select). The problem(s) the library exists "
        "to address — the design objectives motivating it.\n"
        "Allowed: simulation_scalability | limited_qubit_count | "
        "coupling_connectivity_constraints | circuit_depth_optimization | "
        "abstraction_gap | interoperability_portability | "
        "hardware_access_openness | hybrid_hpc_quantum_intergration | "
        "domain_specific_productivity | other | NR\n"
        "  - simulation_scalability: overcoming memory or runtime bottlenecks "
        "when simulating quantum circuits or quantum state evolution on "
        "classical hardware.\n"
        "    SCOPE GUARD: requires that scaling CLASSICAL SIMULATION of "
        "quantum systems (more qubits, larger state vectors, faster "
        "evolution) is framed as an objective — via techniques like "
        "sparse/dense linear algebra, multithreading/OpenMP/MPI, GPU/TPU "
        "acceleration, tensor-network or decision-diagram compression. A bare "
        "'high performance' or 'fast' claim with no tie to simulating quantum "
        "computation does NOT qualify; and executing on REAL hardware is not "
        "simulation.\n"
        "  - limited_qubit_count: executing algorithms that require more "
        "qubits than physically available on target devices.\n"
        "  - coupling_connectivity_constraints: mapping circuits onto limited, "
        "non-all-to-all physical qubit coupling graphs (qubit routing, swap "
        "insertion).\n"
        "  - circuit_depth_optimization: shortening circuit execution length/"
        "layers to fit within target coherence time limits.\n"
        "    SCOPE GUARD: this is QUANTUM circuit-depth/gate-count reduction "
        "ONLY. Generic 'performance', 'speed', or 'efficiency' claims about "
        "classical runtime or memory do NOT qualify (that is "
        "simulation_scalability at most). Code this only when the paper frames "
        "reducing circuit depth / gate count / two-qubit gates as an "
        "objective.\n"
        "  - abstraction_gap: bridging high-level algorithmic/domain "
        "expressions and low-level gate/pulse specifications.\n"
        "    SCOPE GUARD: requires an explicit TWO-level bridge — the paper "
        "must frame connecting a higher layer (algorithm/domain/high-level "
        "language) DOWN TO a lower layer (gates, pulses, hardware "
        "instructions) as an objective. A library merely offering a "
        "high-level or 'easy' API, without framing the descent to low-level "
        "specifications as the point, does NOT qualify (that is at most "
        "domain_specific_productivity). Providing only one level is not an "
        "abstraction gap.\n"
        "  - interoperability_portability: enabling QUANTUM programs, circuits "
        "or models to convert and execute across disparate QUANTUM frameworks "
        "or QPU architectures (e.g. Qiskit<->Cirq translation, cross-vendor "
        "backend targeting, common quantum IR export).\n"
        "    SCOPE GUARD: this is quantum-ecosystem portability ONLY. The "
        "generic software-engineering sense of 'portability' (header-only "
        "code that compiles across OSs/compilers, cross-platform builds) does "
        "NOT qualify. Classical data exchange (e.g. saving/loading matrices "
        "to/from MATLAB, NumPy, or files) is classical I/O, NOT quantum "
        "framework/device portability. Code this ONLY when the paper frames "
        "moving quantum circuits/programs across distinct quantum frameworks "
        "or hardware targets as a design objective.\n"
        "  - hardware_access_openness: providing open or simplified interfaces "
        "to low-level QUANTUM hardware control, pulse shaping, or execution "
        "queues.\n"
        "    SCOPE GUARD: 'open' here means access to hardware control, NOT "
        "open-source licensing. A library being open-source / freely "
        "available does NOT by itself qualify. Code this only when the paper "
        "frames opening or simplifying access to real quantum-device control "
        "or job queues as an objective.\n"
        "  - hybrid_hpc_quantum_intergration: managing low-latency "
        "co-processing, scheduling, or data exchange between high-performance "
        "computing clusters and QPUs.\n"
        "    SCOPE GUARD: requires actual HPC<->QPU (or HPC<->accelerator) "
        "co-processing as a design objective. A purely classical simulator "
        "that happens to use multithreading / OpenMP / MPI / GPUs to speed up "
        "simulation does NOT qualify (that is simulation_scalability).\n"
        "  - domain_specific_productivity: offering dedicated high-level "
        "primitives and abstractions for specific applied domains (chemistry, "
        "finance, optimization, ML).\n"
        "    SCOPE GUARD: generic usability claims ('ease of use', "
        "'user-friendly', 'simple API') do NOT qualify. Code this only when "
        "the paper frames purpose-built primitives for a NAMED application "
        "domain as an objective.\n"
        "  - other: free-text.\n"
        "Code every problem the paper explicitly frames as a design objective. "
        "Do not infer a problem merely because the library happens to help with "
        "it; the paper must frame it as an objective the library was built to "
        "address.\n\n"

        "target_user (multi-select). Who the paper positions as the intended "
        "user of the CURRENT version of the library (not future works or "
        "roadmap audiences).\n"
        "GENERAL RULE: code only audiences the paper explicitly names as "
        "intended users. Do NOT infer an audience from a single example or "
        "benchmark application (a chemistry example does not by itself imply "
        "domain_scientist; a pulse example does not by itself imply "
        "hardware_operator). Broad marketing claims like 'for everyone' or "
        "'from beginners to experts' are insufficient by themselves — require "
        "a concrete audience descriptor before selecting a value. When two "
        "audiences are genuinely plausible from the same passage, prefer the "
        "one the paper foregrounds; do not code both defensively.\n"
        "Allowed: end_quantum_programmer | framework_developer | "
        "hardware_operator | domain_scientist | researcher_tool_builder | "
        "other | NR\n"
        "  - end_quantum_programmer: general developers writing quantum "
        "algorithms or running high-level circuit pipelines.\n"
        "    SCOPE GUARD: this is the user who WRITES quantum programs against "
        "the library's public API to solve their own quantum problem. A "
        "generic mention of 'developers' or 'programmers' with no further "
        "qualifier defaults here, but a mention of developers who EXTEND the "
        "library itself is framework_developer, not this.\n"
        "  - framework_developer: engineers extending production infrastructure "
        "(compiler passes, runtimes, SDK components, plugins).\n"
        "    SCOPE GUARD: requires evidence that users are expected to MODIFY, "
        "EXTEND, or EMBED the library's internals — add compiler passes, "
        "implement backends, write plugins, wire it into a larger runtime. A "
        "user who merely calls the library's public API is end_quantum_"
        "programmer, not this.\n"
        "  - hardware_operator: engineers managing physical experimental setups, "
        "calibration routines, or pulse-level control electronics.\n"
        "    SCOPE GUARD: requires that operating REAL quantum hardware "
        "(calibration, pulse tuning, control electronics, lab experiment "
        "orchestration) is framed as an intended use. A library that merely "
        "EXPOSES pulse-level APIs to algorithm developers does NOT by itself "
        "qualify — the paper must position lab/hardware engineers as intended "
        "users.\n"
        "  - domain_scientist: subject-matter experts (quantum chemists, "
        "material scientists) using domain interfaces without deep "
        "circuit-engineering expertise.\n"
        "    SCOPE GUARD: requires that the paper positions non-quantum-"
        "expert domain practitioners as users AND describes domain-level "
        "entry points (molecules, portfolios, graphs) they can use without "
        "assembling circuits themselves. A chemistry benchmark or optimization "
        "case study alone is NOT sufficient — the paper must frame the domain "
        "expert as the intended user.\n"
        "  - researcher_tool_builder: researchers building experimental "
        "artifacts to investigate a research question (prototypes, benchmarks, "
        "verification harnesses, novel algorithm implementations).\n"
        "    SCOPE GUARD: this is the researcher who BUILDS an experimental "
        "artifact WITH the library to answer their own research question "
        "(new algorithms, benchmarking harnesses, verification prototypes). "
        "A generic mention of 'researchers' or 'scientists' as end users is "
        "NOT automatically this — reserve it for language about prototyping, "
        "experimenting, or building research artifacts on top of the library. "
        "A domain expert applying the library to their science is domain_"
        "scientist, not this.\n"
    ),

    # ---------------------------------------------------------- implementation
    "implementation": (
        "SECTION III — Implementation & Interface. Five fields.\n\n"

        "implementation_language (free text). The programming language the "
        "library itself is written in (e.g. C++, Python, Rust, Julia). NR if "
        "not stated.\n\n"

        "user_interface_language (free text). The language a user writes "
        "against, ONLY IF different from implementation_language. If they are "
        "the same, code NR here.\n"
        "PILOT: tweedledum is C++ with Python bindings → "
        "implementation_language = 'C++', user_interface_language = 'Python'. "
        "Qdislib is Python end-to-end → user_interface_language = 'NR'.\n\n"

        "key_dependencies (free text). List of major external dependencies "
        "the paper names (e.g. NumPy, Qiskit, cuQuantum, MPI, LLVM). NR if "
        "none are named.\n\n"

        "input_representation (multi-select). What form of "
        "quantum-computation specification the library ACCEPTS AS USER INPUT "
        "— i.e., what the user hands to the library at its public API surface "
        "so that the library can act on it.\n"
        "SCOPE: code ONLY forms the paper shows entering the library through "
        "its user-facing entry points: constructor arguments, function "
        "parameters, file/string parsers (e.g. `from_qasm_file`, "
        "`parse(qasm_str)`), CLI/file loaders, or an explicit 'input' the "
        "user provides. Ignore internal data structures, backing storage, "
        "return values, build/link dependencies, or headers the user "
        "includes to compile against the library — those are NOT inputs.\n"
        "EVIDENCE RULE: the supporting quote MUST show the user handing the "
        "form into the library (a parser/reader/loader call, an API that "
        "takes it as an argument, a documented 'accepts as input' statement, "
        "or an example that feeds it into the library). Quotes describing "
        "the library's internal representation ('the internal type is …', "
        "'stored as …', 'built from …') do NOT support this field.\n"
        "Allowed: framework_circuit_object | OpenQASM | Quil | unitary_matrix "
        "| truth_table | Boolean_function | permutation | "
        "high_level_python_function | pulse_schedule | other | NR\n"
        "  - framework_circuit_object: the user passes in a native in-memory "
        "circuit instance of another framework (Qiskit `QuantumCircuit`, "
        "`cirq.Circuit`, `pytket.Circuit`, `pennylane.QNode`) at the library's "
        "API. Recognize framework class names regardless of capitalization, "
        "spacing, or run-together spelling — 'QuantumCircuit', 'quantum "
        "circuit', 'quantumcircuit', or a bare 'circuit' ALL denote this when "
        "the paper's context makes the source framework clear (e.g. Qiskit is "
        "a dependency, or the passage says the user 'submits/passes/hands in' "
        "a circuit object that the library then translates into its own "
        "internal form). Do NOT code this as `other` just because the class "
        "name is written informally. Declaring the library's own circuit class "
        "(e.g. `Bit_circuit bc{bits};`) is NOT this — that is the library's "
        "internal object, not an accepted external input.\n"
        "  - OpenQASM: the library reads OpenQASM text (file or string) via "
        "a parser/loader.\n"
        "  - Quil: the library reads Quil text via a parser/loader.\n"
        "  - unitary_matrix: the user supplies an explicit 2^n x 2^n complex "
        "matrix to a synthesis/decomposition/simulation entry point. Merely "
        "using matrices internally as the storage type does NOT qualify.\n"
        "  - truth_table: the user supplies an input->output bitstring table "
        "to a synthesis/oracle entry point.\n"
        "  - Boolean_function: the user supplies symbolic logic expressions, "
        "Boolean formulas, or logic-network graphs as input.\n"
        "  - permutation: the user supplies a permutation specification over "
        "a finite set of states/indices as input.\n"
        "  - high_level_python_function: the user passes a Python callable / "
        "decorated function (algorithm or cost function) into the library.\n"
        "  - pulse_schedule: the user supplies time-dependent waveforms or "
        "channel-level control instructions as input.\n"
        "  - other: another explicit user-facing input form the paper "
        "describes; set `other_label` to a short phrase.\n"
        "  - NR: the paper does not describe what forms the library accepts "
        "from the user.\n\n"

        "abstraction_level (multi-select). Levels at which the user expresses "
        "computation.\n"
        "CORE DISTINCTION (gate_level vs circuit_level): if the API forces the "
        "user to manage/apply operations DIRECTLY onto the state "
        "representation (imperative or functional state-vector / matrix math, "
        "immediate execution), code gate_level. If the API provides a "
        "first-class circuit-abstraction CONTAINER (gates appended to a "
        "circuit graph/list that is deferred for compilation, optimization, "
        "or dispatch to a backend), code circuit_level.\n"
        "Allowed: pulse_level | gate_level | circuit_level | algorithm_level "
        "| application_level | NR\n"
        "  - pulse_level: direct physical control of analog drive signals "
        "(microwave/laser pulse envelopes, frequencies, durations, "
        "waveforms).\n"
        "    + include: calibration schedules, pulse schedules (Qiskit Pulse, "
        "OpenPulse), arbitrary piecewise waveforms.\n"
        "    - exclude: digital gate definitions with no pulse-timing "
        "control.\n"
        "  - gate_level: direct sequential application of unitary gates, "
        "matrix operators, Kraus channels, or measurements onto states or "
        "subsystems.\n"
        "    + include: direct state evolution (apply(gate, state, target)), "
        "manual state-vector matrix multiplication, immediate instruction "
        "execution.\n"
        "    - exclude: circuit data structures meant to defer execution or "
        "undergo compilation.\n"
        "  - circuit_level: programmatic construction of first-class circuit "
        "objects, composable subroutines, parameterized blocks, or DAGs.\n"
        "    + include: dedicated circuit containers (Circuit(), append(), "
        "compose()), parameterized gates (Rx(theta) blocks), OpenQASM "
        "import/export.\n"
        "    - exclude: applying individual matrix ops sequentially to a "
        "vector/matrix with no persistent circuit object.\n"
        "    NOTE: classical/reversible circuit helpers (reversible bitsets, "
        "classical logic networks) count toward circuit_level ONLY when they "
        "build a persistent quantum-circuit object; a purely classical logic "
        "container that never yields quantum circuitry does not.\n"
        "  - algorithm_level: black-box algorithmic primitives / solvers "
        "configured via high-level problem parameters.\n"
        "    + include: out-of-the-box VQE, QAOA, QPE, Grover, Shor solvers "
        "invoked without the user assembling the circuit.\n"
        "    - exclude: manual implementation of an algorithm from basic "
        "gates/circuits.\n"
        "  - application_level: domain-specific problem formulation where the "
        "user supplies domain objects without quantum-circuit syntax.\n"
        "    + include: molecules / electronic structure (PySCF, Qiskit "
        "Nature), graph optimization / QUBO models, financial portfolios.\n"
        "    - exclude: requiring the user to define Pauli operators or state "
        "transformations manually.\n"
        "Code every level the user-facing surface supports."
    ),

    # --------------------------------------------------------- ir_compilation
    "ir_compilation": (
        "SECTION IV — IR & Compilation. Eight fields.\n\n"

        "provides_custom_ir (yes/no/NR). Whether the library introduces or "
        "defines a quantum-specific intermediate representation of its own.\n"
        "PILOT: an AST from an ordinary parser is NOT a quantum-specific IR by "
        "itself. Absence of discussion is NR, not no.\n"
        "OWNERSHIP RULE: reusing an upstream framework's IR (e.g. importing "
        "Qiskit `QuantumCircuit` / `DAGCircuit` and running Qiskit's own "
        "passes, or handing programs to a downstream compiler unchanged) "
        "without defining new IR types or transformations of its own is `no`, "
        "not `yes`. Code `yes` only when the library defines its OWN "
        "quantum-specific IR types or extends an upstream IR with new node "
        "kinds / passes / semantics that the library itself owns.\n\n"

        "ir_structure (multi-select). Internal organization/form of the IR.\n"
        "Allowed: DAG | operator_instruction_abstraction | phase_polynomial | "
        "decision_diagram | linear_matrix | ESOP_truth_table | "
        "layered_time_sliced | SSA | ZX_graph | tensor_network | other | NR\n"
        "  - DAG: directed acyclic graph of ops with qubit/cbit-dependency "
        "edges.\n"
        "  - operator_instruction_abstraction: linear lists of structured "
        "instruction/operator objects.\n"
        "  - phase_polynomial: representation isolating diagonal phase "
        "operations over Boolean affine subspaces.\n"
        "  - decision_diagram: graph-based compressed representation of "
        "unitaries or state vectors (BDDs, QMDDs).\n"
        "  - linear_matrix: explicit sparse/dense matrix or tensor arrays "
        "during transformation stages.\n"
        "  - ESOP_truth_table: exclusive sum-of-products / logic truth tables "
        "used in reversible synthesis.\n"
        "  - layered_time_sliced: time-step or topological layer groupings.\n"
        "  - SSA: static-single-assignment form tracking quantum values.\n"
        "  - ZX_graph: ZX-calculus graph with spider/edge rewrite semantics.\n"
        "  - tensor_network: tensor-network graph with contraction semantics "
        "AS THE PROGRAM IR, not merely as a simulator backend.\n"
        "CODING NOTE (ownership): Code ONLY the IR forms the surveyed library "
        "itself constructs, transforms, or defines. EXCLUDE forms that belong "
        "to an upstream dependency (e.g. Qiskit's DAG, MLIR's SSA) when the "
        "library merely consumes objects produced by that dependency without "
        "operating on the IR structurally. A sentence like 'Qiskit represents "
        "circuits as Directed Acyclic Graphs' describes Qiskit, not this "
        "library — it supports `DAG` here ONLY if the library actively "
        "manipulates that DAG (adds passes on it, walks or rewrites it, "
        "extends its node types). Same rule for every other value.\n\n"

        "ir_infrastructure (multi-select). Technical substrate the IR is "
        "built on.\n"
        "Allowed: LLVM_based | MLIR_based | host_language_embedded | text_dsl "
        "| serialized_binary | pulse_schedule_format | other | NR\n"
        "  - LLVM_based: Quantum IR built on or extending LLVM (e.g. QIR).\n"
        "  - MLIR_based: IR expressed as one or more MLIR dialects (Catalyst "
        "Quantum dialect, CIRCT-quantum, QSSC).\n"
        "  - host_language_embedded: IR realized as in-memory objects of the "
        "host language (Python classes, C++ templates).\n"
        "CODING NOTE (host_language_embedded): Requires evidence about the "
        "SUBSTRATE — that the IR lives as native in-memory objects of a "
        "general-purpose programming language (e.g. 'circuits are Python "
        "objects', 'represented as instances of class Circuit'). Do NOT "
        "infer it from the IR's PARADIGM or data-structure shape alone. A "
        "statement that the tool uses a graph-based / DAG internal "
        "representation describes the ir_paradigm, not the infrastructure "
        "substrate, and is NOT sufficient evidence for host_language_embedded "
        "unless the text also identifies the host language / native objects "
        "carrying it.\n"
        "  - text_dsl: human-readable textual DSL as the IR or its canonical "
        "exchange form (OpenQASM 2/3, Quil, cQASM, Blackbird).\n"
        "  - serialized_binary: binary/wire-format exchange representation "
        "(QPY, protobuf, MessagePack).\n"
        "  - pulse_schedule_format: dedicated container for calibrated analog "
        "schedules (OpenPulse, Quil-T) — include ONLY when the pulse container "
        "is a distinct IR artifact, not a data class inside another IR.\n"
        "CODING NOTE: LLVM_based / MLIR_based require ACTUAL implemented use, "
        "not a design recommendation or planned migration.\n\n"

        "ir_levels (multi-select). Quantum abstraction levels represented "
        "within the compilation pipeline.\n"
        "Allowed: AST | high_level_quantum | circuit | gate_level | "
        "pulse_level | target_native | other | NR\n"
        "  - AST: syntax-preserving high-level program parse tree.\n"
        "  - high_level_quantum: algorithmic blocks, oracle abstractions, "
        "unbounded control structures.\n"
        "  - circuit: abstract gate compositions before target-topology "
        "constraints.\n"
        "  - gate_level: decomposed elementary gates matching abstract gate "
        "sets.\n"
        "  - pulse_level: calibrated analog signal schedules over hardware "
        "channels.\n"
        "  - target_native: representation strictly conformed to the native "
        "primitives of a specific downstream target — either the basis gates "
        "and topology of a physical QPU, or the native instruction/abstraction "
        "set of a downstream runtime, control framework, or simulator "
        "(e.g. transpiling Qiskit circuits into DAX/ARTIQ real-time control "
        "primitives). The distinguishing property is target-specific lowering, "
        "not the target being hardware.\n"
        "CODING NOTE: Include ONLY levels the surveyed library itself "
        "constructs, represents, or transforms inside its own pipeline. "
        "EXCLUDE levels that appear solely because the library hands work "
        "off to an external tool/backend for execution. If a level is "
        "mentioned only as the native abstraction of a downstream dependency "
        "(e.g. 'X uses Qibo (gate-level) and Qililab (pulse-level) to run "
        "subcircuits'), that level does NOT belong to the library. A gate/"
        "pulse level counts only when the library produces or manipulates "
        "that representation itself.\n\n"

        "compilation_pipeline (free text). Ordered description of major "
        "transformation stages actually reported by the paper (e.g. "
        "'source -> AST -> high-level quantum IR -> circuit -> gate-level -> "
        "target instruction format'). NR otherwise. Include only realized/"
        "current transformations — do NOT insert a hypothetical stage.\n\n"

        "optimization_techniques (multi-select). Mechanisms/passes the "
        "library implements.\n"
        "Allowed: gate_cancellation | gate_fusion | phase_folding | "
        "resynthesis | swap_insertion | other | NR\n"
        "  - gate_cancellation: removing redundant adjacent inverse pairs or "
        "identity operations.\n"
        "  - gate_fusion: combining adjacent single- or two-qubit gates into "
        "single aggregate unitary operations.\n"
        "  - phase_folding: commuting and aggregating rotational phase gates "
        "through CNOT networks.\n"
        "  - resynthesis: re-synthesizing small subcircuits into optimal "
        "target-gate configurations.\n"
        "  - swap_insertion: inserting SWAP or bridge operations to satisfy "
        "hardware connectivity graphs.\n\n"

        "optimization_objectives (multi-select). Cost metrics the library "
        "explicitly targets.\n"
        "Allowed: gate_count_reduction | depth_reduction | T_count_reduction "
        "| two_qubit_gate_reduction | connectivity_satisfaction | "
        "noise_or_fidelity_optimization | runtime_or_latency_reduction | "
        "other | NR\n"
        "  - gate_count_reduction: minimizing total operations, especially "
        "multi-qubit entangling gates (e.g. CNOT count).\n"
        "  - depth_reduction: minimizing the critical execution path / number "
        "of parallel layers.\n"
        "  - T_count_reduction: minimizing non-Clifford T gates for "
        "fault-tolerant implementation efficiency.\n"
        "  - two_qubit_gate_reduction: specifically minimizing entangling-gate "
        "count (CNOT, CZ).\n"
        "  - connectivity_satisfaction: producing a circuit executable on the "
        "target hardware coupling graph.\n"
        "  - noise_or_fidelity_optimization: maximizing expected fidelity "
        "using hardware error rates and coherence times.\n"
        "  - runtime_or_latency_reduction: minimizing wall-clock execution "
        "time on target hardware.\n"
        "  - other: free-text extension; set `other_label` to a short phrase "
        "naming the cost metric.\n"
        "Code every objective the paper explicitly names as a target of the "
        "library's optimization passes. Do NOT infer an objective from a pass "
        "existing (e.g. the presence of gate_cancellation does not by itself "
        "imply gate_count_reduction as a stated objective).\n\n"

        "synthesis_capabilities (multi-select). Where the library synthesizes "
        "circuits from higher-level specifications. Code each capability only "
        "when the paper explicitly describes the library GENERATING A QUANTUM "
        "CIRCUIT (a sequence of gates / a reversible logic network / a gate-"
        "level program) from that kind of specification. Do NOT infer "
        "synthesis support from generic gate decomposition, simulation, "
        "state-vector or density-matrix manipulation, or a bare mention that "
        "the library 'supports' a topic without describing a circuit-"
        "generation pipeline.\n"
        "REJECT-EXAMPLES (all NOT synthesis):\n"
        "  * permuting subsystems of a state vector or density matrix (e.g. "
        "``syspermute()``) — this is linear-algebra reindexing, not "
        "permutation_synthesis.\n"
        "  * a generic sentence like 'the library supports classical "
        "reversible logic' with no described synthesis flow from a Boolean "
        "spec to a circuit — this is NOT Boolean_oracle_synthesis.\n"
        "  * applying a precomputed unitary to a state vector — NOT "
        "unitary_decomposition.\n"
        "  * numerically integrating exp(-iHt) as a matrix on a simulator "
        "without producing a gate-level circuit — NOT Hamiltonian_simulation.\n"
        "Allowed: unitary_decomposition | Boolean_oracle_synthesis | "
        "permutation_synthesis | linear_reversible_synthesis | "
        "Hamiltonian_simulation | NR\n"
        "  - unitary_decomposition: compiling an arbitrary unitary matrix or "
        "general unitary operator into a sequence of discrete universal gates, "
        "such as QSD or KAK decomposition. The output must be a gate "
        "sequence.\n"
        "  - Boolean_oracle_synthesis: translating a classical Boolean function, "
        "Boolean formula, truth table, or logic network into a quantum "
        "reversible oracle CIRCUIT. The paper must describe the input spec "
        "and the resulting reversible/quantum circuit — a bare claim of "
        "'reversible logic support' is insufficient.\n"
        "  - permutation_synthesis: synthesizing a quantum CIRCUIT (gate "
        "sequence) that realizes a specified classical permutation of basis "
        "states, bit strings, or indices. Permuting subsystems of a "
        "state/matrix representation is NOT this.\n"
        "  - linear_reversible_synthesis: synthesizing a linear reversible "
        "CIRCUIT, such as a CNOT-only network, from a binary linear "
        "transformation.\n"
        "  - Hamiltonian_simulation: synthesizing CIRCUIT approximations for "
        "physical-system evolution operators generated by a Hamiltonian, "
        "such as Trotter-Suzuki product formulas or qubitization. Numerical "
        "matrix exponentiation on a simulator is NOT this."
    ),

    # ------------------------------------------------------------------- qaas
    "qaas": (
        "SECTION V — QaaS Access. Seven fields.\n\n"

        "remote_hardware_submission (yes/no/NR). Whether the library provides "
        "a documented path from user code to a remote physical quantum device.\n"
        "PILOT: experimental hardware execution is NOT required for 'yes' — a "
        "documented submission path is sufficient (execution evidence lives "
        "in 8.2 evaluation_platform). 'no' requires explicit exclusion: the "
        "paper states the library is simulator-only by design, has no "
        "submission path, or places hardware out of scope. Absence of any "
        "discussion resolves to NR.\n\n"

        "cloud_providers_supported (multi-select). Cloud quantum services with "
        "explicitly documented support.\n"
        "Allowed: IBM-Quantum | AWS-Braket | Azure-Quantum | Google-Quantum | "
        "Rigetti-QCS | IonQ-Cloud | Quandela | on-premise-institutional | "
        "other | NR\n\n"

        "authentication_mechanism (multi-select). How the client's identity is "
        "established and verified with the QaaS endpoint.\n"
        "Allowed: api_token | oauth2_oidc | cloud_iam | workspace_credentials "
        "| ssh_key | mtls_client_cert | jwt_signed_token | kerberos | "
        "none_anonymous | other | NR\n"
        "  - api_token: long-lived bearer token or API key sent in headers or "
        "config (IBM Quantum API token, IonQ API key, Xanadu Cloud token).\n"
        "  - oauth2_oidc: OAuth 2.0 / OpenID Connect flow issuing short-lived "
        "access tokens (Azure Quantum via AAD, Rigetti QCS user login).\n"
        "  - cloud_iam: cloud-provider IAM with signed requests or role "
        "assumption (AWS Braket SigV4/IAM, GCP service accounts).\n"
        "  - workspace_credentials: username + password against a provider "
        "portal or workspace login.\n"
        "  - ssh_key: public-key SSH auth, typically for on-prem or "
        "HPC-integrated deployments.\n"
        "  - mtls_client_cert: mutual TLS with client certificates for M2M "
        "auth.\n"
        "  - jwt_signed_token: signed JWT presented directly (not via full "
        "OAuth flow), e.g. pre-issued service tokens.\n"
        "  - kerberos: Kerberos ticket-based auth, common in HPC login "
        "contexts.\n"
        "  - none_anonymous: no authentication required (local HTTP "
        "simulators, open sandbox endpoints).\n\n"

        "communication_protocol (multi-select). Transport/wire protocol "
        "carrying submissions and results.\n"
        "Allowed: https_rest | grpc | websocket | graphql | ssh_tunnel | "
        "message_queue | local_ipc | custom_tcp | other | NR\n"
        "  - https_rest: RESTful HTTP(S) over TLS.\n"
        "  - grpc: gRPC over HTTP/2 with protobuf payloads.\n"
        "  - websocket: persistent WebSocket, typically for job-status "
        "streaming or interactive sessions.\n"
        "  - graphql: GraphQL over HTTPS.\n"
        "  - ssh_tunnel: job submission over SSH (scp/sftp, or SSH-wrapped "
        "RPC), typical of HPC-integrated backends. REQUIRES explicit mention "
        "of 'SSH', 'Secure Shell', 'scp', 'sftp', or a concrete SSH-based "
        "tool (e.g. OpenSSH, ssh port forwarding). Generic phrasing like "
        "'port forwarding', 'routed via CPU nodes', 'tunneled through a "
        "login node', or 'gateway node' is NOT sufficient — those describe "
        "network topology, not the transport protocol.\n"
        "  - message_queue: asynchronous queue transport (AMQP, MQTT, Kafka).\n"
        "  - local_ipc: local IPC (Unix sockets, shared memory) for co-located "
        "classical/quantum workflows.\n"
        "  - custom_tcp: proprietary TCP protocol not fitting the above.\n\n"

        "job_lifecycle_support (multi-select). Explicit support for "
        "job-management operations.\n"
        "Allowed: submit | queue_status | cancel | retrieve_results | "
        "job_metadata | batch_submission | NR\n"
        "Each value is coded only when the paper explicitly names or "
        "demonstrates that operation on remote jobs.\n\n"

        "execution_mode (multi-select).\n"
        "Allowed: synchronous_blocking | asynchronous | streaming | "
        "interactive_session | NR\n"
        "  - synchronous_blocking: client thread halts until remote execution "
        "returns.\n"
        "  - asynchronous: submissions return a job handle/promise for later "
        "polling or callbacks.\n"
        "  - streaming: continuous data transfer or mid-circuit telemetry "
        "during execution.\n"
        "  - interactive_session: dedicated low-latency reservation blocks "
        "for rapid iterative execution (e.g. VQE inner loops).\n\n"

        "results_representation (free text). Format of results returned to "
        "the user (e.g. counts dict, list of bitstrings, ExpectationValue "
        "object, Result JSON schema). NR if not described."
    ),

    # ---------------------------------------------------------------- interop
    "interop": (
        "SECTION VI — Interoperability & Portability. Five fields.\n\n"

        "SECTION-WIDE EVIDENCE RULE. All fields in this section describe the "
        "SURVEYED library's OWN present capabilities. DO NOT locate supporting "
        "spans in sections that describe other work or future intent: "
        "'Related Work', 'Prior Work', 'Background', 'Motivation', "
        "'Discussion', 'Conclusion', 'Future Work', 'Outlook', or "
        "acknowledgements. Text in those sections typically describes "
        "capabilities of OTHER libraries (mistaggable as the surveyed "
        "library's) or ASPIRATIONS the surveyed library has not yet "
        "implemented (mistaggable as present capability). Prefer spans "
        "from architecture, design, implementation, API, examples, or "
        "evaluation sections. If the ONLY supporting evidence for a value "
        "lives in a related-work or future-work section, do NOT select "
        "that value — record NR instead.\n\n"

        "framework_conversion (yes/no/NR). Whether the library implements an "
        "actual conversion process that translates a quantum program from one "
        "distinct quantum framework into another distinct quantum framework, "
        "including the source and target representations or conversion path. "
        "A valid conversion must involve at least TWO frameworks (for example, "
        "Qiskit -> Cirq, Qiskit <-> DAX, or Cirq -> a framework-specific "
        "program representation). Do not code yes for merely supporting multiple "
        "backends, executing on multiple vendors, parsing one external format, "
        "or exposing a single framework through several representations.\n\n"

        "framework_interop (multi-select). Frameworks with which the library "
        "exchanges programs via converters, adapters, or plugin bridges — "
        "OBJECT-LEVEL bridges only.\n"
        "Allowed: Qiskit | Cirq | PyQuil | Q# | Qibo | pytket | PennyLane | "
        "ProjectQ | Braket_SDK | Strawberry_Fields | other | NR\n"
        "PILOT: include a framework when the library provides a documented "
        "path to import from or export to that framework's native circuit/"
        "program object (qiskit.QuantumCircuit, cirq.Circuit, pytket.Circuit, "
        "etc.). EXCLUDE cases where the library merely runs on the same "
        "hardware, or shares a text IR (OpenQASM, QIR) without an object-level "
        "bridge — those belong in ir_format_interop (6.3), not here.\n\n"

        "ir_format_interop (multi-select). Intermediate representation and "
        "exchange formats the library reads from or writes to as an EXTERNAL "
        "handoff surface — i.e. for exchanging programs with third-party "
        "tools, not as the library's own internal IR.\n"
        "Allowed: OpenQASM2 | OpenQASM3 | QIR | Quil | cQASM | Blackbird | "
        "QPY | other | NR\n"
        "Text-IR sharing without an object-level framework bridge belongs "
        "here, not in framework_interop.\n\n"

        "backend_agnosticism (yes/no/NR). Whether the library is designed to "
        "abstract over multiple hardware backends without user code changes.\n\n"

        "vendor_lock_in_stance (single-select).\n"
        "Allowed: vendor_native_by_design | vendor_neutral_by_design | "
        "bridge_crossing_vendors | NR\n"
        "  - vendor_native_by_design: explicitly built to serve one "
        "proprietary hardware/software ecosystem (e.g. Qiskit for IBM).\n"
        "  - vendor_neutral_by_design: the library currently ships with "
        "wired-up support for two or more independent vendor ecosystems on "
        "equal footing, exposing a backend-agnostic API that the user can "
        "point at any of them without rewriting programs. Aspirational or "
        "future-work language ('can be retargeted to...', 'is designed to "
        "support...', 'plans to add...') does NOT qualify — evidence must "
        "describe present, implemented multi-vendor coverage.\n"
        "  - bridge_crossing_vendors: built as a translation or intermediate "
        "layer whose purpose is to connect two or more distinct third-party "
        "ecosystems (e.g. transpiling Qiskit programs onto DAX/ARTIQ). "
        "Applies even when only one source and one target are currently "
        "wired up, as long as those two live in separate vendor ecosystems; "
        "the distinguishing property is directional cross-ecosystem "
        "lowering, not a backend-agnostic user API. Stated ambitions to "
        "later add more targets do NOT upgrade this to "
        "vendor_neutral_by_design."
    ),

    # -------------------------------------------------------------- execution
    "execution": (
        "SECTION VII — Execution, Backend & Hybrid Orchestration. Five "
        "fields.\n\n"

        "execution_targets (multi-select). Where compiled/prepared programs "
        "can be executed.\n"
        "Allowed: statevector-simulator | density-matrix-simulator | "
        "tensor-network-simulator | stabilizer-simulator | noisy-simulator | "
        "superconducting-hardware | trapped-ion-hardware | photonic-hardware "
        "| neutral-atom-hardware | analog-hardware | other | NR\n"
        "  - statevector-simulator: classical simulator tracking the full "
        "2^n complex amplitude vector of an n-qubit system under ideal "
        "unitary evolution.\n"
        "  - density-matrix-simulator: classical simulator evolving a "
        "2^n x 2^n density matrix to model mixed states, open-system "
        "dynamics, and decoherence.\n"
        "  - tensor-network-simulator: classical simulator representing "
        "states/operators as contracted tensor networks (e.g. MPS, PEPS, "
        "TTN) to scale to larger systems with bounded entanglement.\n"
        "  - stabilizer-simulator: efficient Clifford-only simulator "
        "(Gottesman–Knill) tracking stabilizer/Pauli generators instead of "
        "amplitudes; polynomial-time for Clifford circuits + Pauli "
        "measurements.\n"
        "  - noisy-simulator: classical simulator that applies hardware-"
        "calibrated or parameterized noise channels (relaxation, dephasing, "
        "depolarizing, readout error) to emulate real QPU behavior. A "
        "statevector/density-matrix engine counts here ONLY when noise "
        "channels are actually configured/applied, not merely supported.\n"
        "  - superconducting-hardware: physical QPUs using solid-state "
        "superconducting circuits (typically transmons with Josephson "
        "junctions) at millikelvin temperatures, driven by microwave "
        "pulses.\n"
        "  - trapped-ion-hardware: physical QPUs encoding qubits in the "
        "electronic/hyperfine states of ions confined by electromagnetic "
        "traps and manipulated by laser or RF fields.\n"
        "  - photonic-hardware: physical QPUs encoding information in "
        "photonic degrees of freedom (polarization, path, squeezed modes) "
        "processed through linear-optical circuits and single-photon or "
        "homodyne detectors.\n"
        "  - neutral-atom-hardware: physical QPUs trapping neutral atoms "
        "in optical-tweezer arrays and entangling them via laser excitation "
        "to Rydberg states.\n"
        "  - analog-hardware: specialized quantum processors that solve "
        "problems by continuously evolving a tunable Hamiltonian rather "
        "than by discrete gate application (e.g. quantum annealers, "
        "analog Rydberg simulators, coherent Ising machines).\n"
        "CODING NOTE: Include ONLY targets the library can actually dispatch "
        "to — either through its own execution engine or through a wired-up "
        "backend/provider interface. A target merely named in related-work "
        "or future-work discussion does NOT count.\n\n"

        "simulator_backends (multi-select). Where the library or its "
        "dependencies simulate — a fixed hardware-architecture enum, NOT "
        "free-text simulator product names.\n"
        "Allowed: CPU_single | CPU_multi_threaded | CPU_distributed | "
        "GPU_single | GPU_multi | TPU | NR\n"
        "  - CPU_single: execution restricted to one CPU core/thread.\n"
        "  - CPU_multi_threaded: shared-memory parallel execution across "
        "multiple local CPU cores (e.g. OpenMP).\n"
        "  - CPU_distributed: distributed-memory execution across clustered "
        "nodes (e.g. MPI).\n"
        "  - GPU_single: single-GPU accelerated execution.\n"
        "  - GPU_multi: multi-GPU execution across one or more host nodes.\n"
        "  - TPU: TPU hardware acceleration.\n"
        "Record CPU/GPU architecture only when the paper explicitly states "
        "the specific variant. Do NOT infer CPU_single merely because a "
        "simulator is implemented in a conventional language.\n"
        "CRITICAL — count evidence must be explicit:\n"
        "  - A bare mention of GPU support, a GPU-accelerated backend, or a "
        "GPU library (cuStateVec, cuQuantum, cuTensorNet, custatevec, "
        "qsim-cuda, ...) is NOT enough to pick GPU_single or GPU_multi. "
        "Neither is a phrase like 'for GPU-accelerated runs' or 'runs on GPU'. "
        "The paper must explicitly say one GPU vs multiple/many/N GPUs (or "
        "'multi-GPU', 'across GPUs', 'GPU cluster', a specific GPU count).\n"
        "  - Same rule for CPU: 'runs on CPU' or 'CPU backend' alone is NOT "
        "enough. The paper must explicitly say single-core/single-thread vs "
        "multi-threaded/OpenMP vs distributed/MPI.\n"
        "  - If GPU (or CPU) acceleration is stated but the single-vs-many "
        "distinction is absent from the quoted span, do NOT invent one — "
        "leave that architecture out of the selections. Code NR only when "
        "the paper says nothing about simulator hardware at all.\n\n"

        "hybrid_orchestration_support (yes/no/NR). Whether the library "
        "coordinates execution across heterogeneous classical + quantum "
        "resources (CPU/GPU/QPU scheduling, workflow management).\n\n"

        "orchestration_mechanism (free text). If hybrid_orchestration_support "
        "is yes, brief description (PyCOMPSs task graph, session-based "
        "coordination, custom scheduler, ...). NR otherwise.\n\n"

        "parallelism_strategy (multi-select). How the library exploits "
        "parallelism, if reported.\n"
        "Allowed: multi_threading | multi_processing | distributed_nodes | "
        "GPU_acceleration | vectorization | gate_level_parallelism | "
        "circuit_level_parallelism | NR\n"
        "  - multi_threading: concurrent execution within a single "
        "shared-memory OS process.\n"
        "  - multi_processing: concurrent execution across distinct processes "
        "on one host.\n"
        "  - distributed_nodes: message-passing parallel coordination across "
        "networked cluster machines.\n"
        "  - GPU_acceleration: offloading linear algebra or circuit "
        "evaluation to GPU kernels.\n"
        "  - vectorization: SIMD CPU instructions (AVX-512, ...) for "
        "inner-loop arrays.\n"
        "  - gate_level_parallelism: scheduling multiple independent gate "
        "operations simultaneously within a single timestep across disjoint "
        "qubits.\n"
        "  - circuit_level_parallelism: splitting one circuit into pieces "
        "that execute concurrently. Includes circuit cutting / subcircuit "
        "partitioning (a large circuit cut into smaller subcircuits run in "
        "parallel and later stitched back together), as well as reducing "
        "circuit depth by restructuring so more gates appear in each "
        "parallel layer."
    ),

    # ------------------------------------------------------------- evaluation
    "evaluation": (
        "SECTION VIII — Evaluation. Six fields.\n\n"

        "evaluation_method (multi-select).\n"
        "Allowed: quantitative_benchmark | case_study | comparative_study | "
        "proof_of_concept_demo | qualitative_only | formal_analysis | NR\n"
        "  - quantitative_benchmark: systematic performance measurement in "
        "which one or more parameters (e.g. circuit depth, qubit count, "
        "problem size, shot count) are varied and numeric metrics are "
        "reported, typically averaged over repeated trials. Requires a "
        "sweep or scaling table/plot, not just a single measured number.\n"
        "  - case_study: detailed end-to-end evaluation on one or more "
        "concrete domain problems.\n"
        "  - comparative_study: head-to-head empirical comparison of the "
        "surveyed library against one or more DISTINCT, EXTERNALLY EXISTING "
        "artefacts (other libraries, published tools, prior compilers). An "
        "internally constructed baseline — an ablation, a 'naive version of "
        "our own pipeline', a stripped-down variant of the proposed "
        "approach — does NOT qualify; that is part of a quantitative "
        "benchmark or ablation, not a comparative study.\n"
        "  - proof_of_concept_demo: illustrative run intended only to "
        "demonstrate that the proposed approach FUNCTIONS end-to-end, with "
        "no parameter sweep, no scaling analysis, and no repeated-trial "
        "averaging. If the paper varies any parameter, reports averages "
        "over multiple trials, or measures overhead systematically, the "
        "evaluation is a quantitative_benchmark, NOT a "
        "proof_of_concept_demo.\n"
        "  - qualitative_only: usability/design-pattern discussion without "
        "numeric execution data.\n"
        "  - formal_analysis: mathematical proofs / asymptotic complexity / "
        "worst-case bounds.\n\n"

        "evaluation_platform (multi-select). NOTE: there is NO ``both`` "
        "value — code ``classical_simulator`` and ``real_quantum_hardware`` "
        "as two separate selections when both apply.\n"
        "Allowed: classical_simulator | real_quantum_hardware | "
        "mathematical_analysis | NR\n\n"

        "baselines_compared (free text). List of libraries/tools compared "
        "against. Use the literal string 'none' if the paper reports no "
        "comparison; NR if the paper does not discuss baselines at all.\n\n"

        "metrics_reported (multi-select).\n"
        "Allowed: execution_time | circuit_depth | gate_count | qubit_count "
        "| T_count | memory_usage | fidelity | quantum_volume | "
        "scalability-curve | speedup | correctness-verification | other | NR\n"
        "  - execution_time: wall-clock runtime, CPU/QPU execution duration, "
        "or latency.\n"
        "  - circuit_depth: longest sequence of dependent gates in the "
        "resulting circuit.\n"
        "  - gate_count: total count of discrete quantum gates.\n"
        "  - qubit_count: number of physical or virtual qubits required.\n"
        "  - T_count: number of non-Clifford T gates in compiled outputs.\n"
        "  - memory_usage: RAM, VRAM, or peak storage allocated during "
        "execution.\n"
        "  - fidelity: state fidelity, process fidelity, average gate "
        "fidelity, or process-matrix accuracy — measuring closeness of a "
        "produced quantum state or channel to an intended target. Reported "
        "per circuit, per operation, or aggregated over a benchmark set.\n"
        "  - quantum_volume: largest n such that a device passes the "
        "heavy-output threshold on n-qubit depth-n random square circuits — a "
        "device-level holistic benchmark, distinct from per-circuit fidelity.\n"
        "  - scalability-curve: performance metrics plotted or tabulated "
        "against increasing problem/qubit sizes.\n"
        "  - speedup: explicit relative acceleration factor compared to "
        "baseline tools or classical alternatives.\n"
        "  - correctness-verification: verification of unitary equivalence, "
        "output-state overlap, or formal assertions.\n"
        "  - other: free-text extension for a numerically reported metric "
        "that does not fit any of the above.\n"
        "Code every metric the paper reports numerically. NR only when the "
        "paper reports no evaluation metrics at all.\n\n"

        "largest_circuit_reported (free text). Qubit count and/or depth of "
        "the largest problem instance evaluated (e.g. '127 qubits, depth 40'). "
        "Report qubit counts ONLY for evaluations on classical_simulator "
        "and/or real_quantum_hardware — do NOT include qubit counts from "
        "classical reversible-logic evaluations. If evaluation_platform "
        "includes BOTH classical_simulator AND real_quantum_hardware, the "
        "value MUST report the largest qubit count on each separately "
        "(e.g. '30 qubits on classical simulator; 7 qubits on real "
        "hardware'). NR if not stated.\n\n"

        "reproducibility_artifacts (multi-select).\n"
        "Allowed: source-code-released | benchmark-scripts-released | "
        "datasets-released | NR\n"
        "  - source-code-released: openly accessible repository or archive "
        "containing the library source code.\n"
        "  - benchmark-scripts-released: runnable scripts or harnesses used "
        "to produce the paper's figures/tables.\n"
        "  - datasets-released: input circuits, problem specifications, or "
        "measurement logs made publicly available.\n"
        "Code NR only when the paper mentions no released artifacts at all."
    ),

    # ------------------------------------------------------------ limitations
    "limitations": (
        "SECTION IX — Trade-offs & Limitations. Three fields.\n\n"

        "stated_trade_offs (free text). Deliberate design costs the paper "
        "acknowledges (e.g. 'cutting adds exponential post-processing "
        "overhead'; 'sparse matrices avoided for simplicity at cost of "
        "memory'). Distinct from bugs or omissions — these are conscious "
        "compromises the authors accept. NR otherwise.\n\n"

        "acknowledged_limitations (free text). Shortcomings the paper "
        "explicitly identifies as open problems, unsupported cases, or future "
        "work. NR otherwise.\n\n"

        "scalability_boundary (free text). The largest problem size, qubit "
        "count, or workload the paper CLAIMS is feasible (which may exceed "
        "the largest instance actually evaluated in 8.5). NR otherwise."
    ),
}


# Combined instruction for the default single-call (merged) extractor.
MERGED_INSTRUCTION = (
    MERGED_HEADER
    + "\n\n".join(
        f"## {name}\n{text}" for name, text in CATEGORY_INSTRUCTIONS.items()
    )
)


__all__ = [
    "LOCATE_PROMPT",
    "STRONG_SYSTEM_GUARDRAILS",
    "STRICT_RETRY_SUFFIX",
    "MERGED_HEADER",
    "CATEGORY_INSTRUCTIONS",
    "MERGED_INSTRUCTION",
]
