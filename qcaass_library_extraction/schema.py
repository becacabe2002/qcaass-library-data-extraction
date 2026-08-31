from __future__ import annotations

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator


# ---------------------------------------------------------------------------
# Evidence wrappers (reused verbatim from the lang project)
# ---------------------------------------------------------------------------

class EvidenceRef(BaseModel):
    """Per-value evidence anchor for non-NR coded values."""
    model_config = ConfigDict(extra="ignore")

    evidence: str = ""
    section: str = ""
    extraction_note: str | None = None


class _CodedBase(BaseModel):
    """Base for single-value coded fields: pair a Literal value with evidence."""
    model_config = ConfigDict(extra="ignore")

    evidence: str = ""
    section: str = ""
    extraction_note: str | None = None
    # ``value`` is redeclared in each subclass with the field-specific Literal.


class YesNoNR(_CodedBase):
    """Enum: yes / no / NR. Partial mentions resolve to yes per the codebook preamble."""
    value: Literal["yes", "no", "NR"] = "NR"


class FreeText(BaseModel):
    """Free-text coded field. ``value`` is the extracted text or ``"NR"``."""
    model_config = ConfigDict(extra="ignore")

    value: str = "NR"
    evidence: str = ""
    section: str = ""
    extraction_note: str | None = None


class _MultiSelection(BaseModel):
    """One selected value within a MultiCode field, with its own evidence."""
    model_config = ConfigDict(extra="ignore")

    evidence: str = ""
    section: str = ""
    extraction_note: str | None = None
    other_label: str | None = None
    # ``value`` is redeclared in each subclass with the field-specific Literal.


class _MultiCode(BaseModel):
    """Base for multi-select wrappers. Dedupes ``selections`` by ``.value``
    (first-wins) so a code the model repeats does not render twice."""
    model_config = ConfigDict(extra="ignore")

    @field_validator("selections", mode="after", check_fields=False)
    @classmethod
    def _dedupe_selections(cls, sels):
        seen: set[str] = set()
        out = []
        for s in sels:
            if s.value in seen:
                continue
            seen.add(s.value)
            out.append(s)
        return out


# ---------------------------------------------------------------------------
# §I Identity — evidence-free bibliographic metadata
# ---------------------------------------------------------------------------

class IdentitySection(BaseModel):
    """Bibliographic identity — free text with no evidence protocol."""
    model_config = ConfigDict(extra="ignore")

    library_name: FreeText = Field(default_factory=FreeText)       # 1.1
    version_studied: FreeText = Field(default_factory=FreeText)    # 1.2
    source_repository: FreeText = Field(default_factory=FreeText)  # 1.3
    license: FreeText = Field(default_factory=FreeText)            # 1.4


# ---------------------------------------------------------------------------
# §II Classification
# ---------------------------------------------------------------------------

_LIBRARY_ROLE = Literal[
    "simulator", "compiler_transiler", "synthesis",
    "circuit_cutting_partitioning", "hybrid_orchestration",
    "hardware_control_bridge", "sdk", "algorithm_library",
    "utility_other", "NR",
]


class _LibraryRoleSel(_MultiSelection):
    value: _LIBRARY_ROLE


class LibraryRole(_MultiCode):
    """2.1 library_role (multi-select)."""
    selections: list[_LibraryRoleSel] = Field(default_factory=list)


_PROBLEM_ADDRESSED = Literal[
    "simulation_scalability", "limited_qubit_count",
    "coupling_connectivity_constraints", "circuit_depth_optimization",
    "abstraction_gap", "interoperability_portability",
    "hardware_access_openness", "hybrid_hpc_quantum_intergration",
    "domain_specific_productivity", "other", "NR",
]


class _ProblemAddressedSel(_MultiSelection):
    value: _PROBLEM_ADDRESSED


class ProblemAddressed(_MultiCode):
    """2.3 problem_addressed (multi-select)."""
    selections: list[_ProblemAddressedSel] = Field(default_factory=list)


_TARGET_USER = Literal[
    "end_quantum_programmer", "framework_developer", "hardware_operator",
    "domain_scientist", "researcher_tool_builder", "other", "NR",
]


class _TargetUserSel(_MultiSelection):
    value: _TARGET_USER


class TargetUser(_MultiCode):
    """2.4 target_user (multi-select)."""
    selections: list[_TargetUserSel] = Field(default_factory=list)


class ClassificationSection(BaseModel):
    model_config = ConfigDict(extra="ignore")

    library_role: LibraryRole = Field(default_factory=LibraryRole)          # 2.1
    domain_application: FreeText = Field(default_factory=FreeText)          # 2.2
    problem_addressed: ProblemAddressed = Field(default_factory=ProblemAddressed)  # 2.3
    target_user: TargetUser = Field(default_factory=TargetUser)             # 2.4


# ---------------------------------------------------------------------------
# §III Implementation & Interface
# ---------------------------------------------------------------------------

_INPUT_REPRESENTATION = Literal[
    "framework_circuit_object", "OpenQASM", "Quil", "unitary_matrix",
    "truth_table", "Boolean_function", "permutation",
    "high_level_python_function", "pulse_schedule", "other", "NR",
]


class _InputRepresentationSel(_MultiSelection):
    value: _INPUT_REPRESENTATION


class InputRepresentation(_MultiCode):
    """3.4 input_representation (multi-select)."""
    selections: list[_InputRepresentationSel] = Field(default_factory=list)


_ABSTRACTION_LEVEL = Literal[
    "pulse_level", "gate_level", "circuit_level",
    "algorithm_level", "application_level", "NR",
]


class _AbstractionLevelSel(_MultiSelection):
    value: _ABSTRACTION_LEVEL


class AbstractionLevel(_MultiCode):
    """3.5 abstraction_level (multi-select)."""
    selections: list[_AbstractionLevelSel] = Field(default_factory=list)


class ImplementationSection(BaseModel):
    model_config = ConfigDict(extra="ignore")

    implementation_language: FreeText = Field(default_factory=FreeText)       # 3.1
    user_interface_language: FreeText = Field(default_factory=FreeText)       # 3.2
    key_dependencies: FreeText = Field(default_factory=FreeText)              # 3.3
    input_representation: InputRepresentation = Field(default_factory=InputRepresentation)  # 3.4
    abstraction_level: AbstractionLevel = Field(default_factory=AbstractionLevel)  # 3.5


# ---------------------------------------------------------------------------
# §IV Intermediate Representation & Compilation
# ---------------------------------------------------------------------------

_IR_STRUCTURE = Literal[
    "DAG", "operator_instruction_abstraction", "phase_polynomial",
    "decision_diagram", "linear_matrix", "ESOP_truth_table",
    "layered_time_sliced", "SSA", "ZX_graph", "tensor_network",
    "other", "NR",
]


class _IrStructureSel(_MultiSelection):
    value: _IR_STRUCTURE


class IrStructure(_MultiCode):
    """4.2 ir_structure (multi-select)."""
    selections: list[_IrStructureSel] = Field(default_factory=list)


_IR_INFRASTRUCTURE = Literal[
    "LLVM_based", "MLIR_based", "host_language_embedded",
    "text_dsl", "serialized_binary", "pulse_schedule_format",
    "other", "NR",
]


class _IrInfrastructureSel(_MultiSelection):
    value: _IR_INFRASTRUCTURE


class IrInfrastructure(_MultiCode):
    """4.3 ir_infrastructure (multi-select)."""
    selections: list[_IrInfrastructureSel] = Field(default_factory=list)


_IR_LEVELS = Literal[
    "AST", "high_level_quantum", "circuit", "gate_level",
    "pulse_level", "target_native", "other", "NR",
]


class _IrLevelsSel(_MultiSelection):
    value: _IR_LEVELS


class IrLevels(_MultiCode):
    """4.4 ir_levels (multi-select)."""
    selections: list[_IrLevelsSel] = Field(default_factory=list)


_OPTIMIZATION_TECHNIQUES = Literal[
    "gate_cancellation", "gate_fusion", "phase_folding",
    "resynthesis", "swap_insertion", "other", "NR",
]


class _OptimizationTechniquesSel(_MultiSelection):
    value: _OPTIMIZATION_TECHNIQUES


class OptimizationTechniques(_MultiCode):
    """4.6 optimization_techniques (multi-select)."""
    selections: list[_OptimizationTechniquesSel] = Field(default_factory=list)


_OPTIMIZATION_OBJECTIVES = Literal[
    "gate_count_reduction", "depth_reduction", "T_count_reduction",
    "two_qubit_gate_reduction", "connectivity_satisfaction",
    "noise_or_fidelity_optimization", "runtime_or_latency_reduction",
    "other", "NR",
]


class _OptimizationObjectivesSel(_MultiSelection):
    value: _OPTIMIZATION_OBJECTIVES


class OptimizationObjectives(_MultiCode):
    """4.7 optimization_objectives (multi-select)."""
    selections: list[_OptimizationObjectivesSel] = Field(default_factory=list)


_SYNTHESIS_CAPABILITIES = Literal[
    "unitary_decomposition", "Boolean_oracle_synthesis",
    "permutation_synthesis", "linear_reversible_synthesis",
    "Hamiltonian_simulation", "other", "NR",
]


class _SynthesisCapabilitiesSel(_MultiSelection):
    value: _SYNTHESIS_CAPABILITIES


class SynthesisCapabilities(_MultiCode):
    """4.8 synthesis_capabilities (multi-select)."""
    selections: list[_SynthesisCapabilitiesSel] = Field(default_factory=list)


class IrCompilationSection(BaseModel):
    model_config = ConfigDict(extra="ignore")

    provides_custom_ir: YesNoNR = Field(default_factory=YesNoNR)             # 4.1
    ir_structure: IrStructure = Field(default_factory=IrStructure)           # 4.2
    ir_infrastructure: IrInfrastructure = Field(default_factory=IrInfrastructure)  # 4.3
    ir_levels: IrLevels = Field(default_factory=IrLevels)                    # 4.4
    compilation_pipeline: FreeText = Field(default_factory=FreeText)         # 4.5
    optimization_techniques: OptimizationTechniques = Field(default_factory=OptimizationTechniques)  # 4.6
    optimization_objectives: OptimizationObjectives = Field(default_factory=OptimizationObjectives)  # 4.7
    synthesis_capabilities: SynthesisCapabilities = Field(default_factory=SynthesisCapabilities)  # 4.8


# ---------------------------------------------------------------------------
# §V QaaS Access
# ---------------------------------------------------------------------------

_CLOUD_PROVIDERS = Literal[
    "IBM-Quantum", "AWS-Braket", "Azure-Quantum", "Google-Quantum",
    "Rigetti-QCS", "IonQ-Cloud", "Quandela",
    "on-premise-institutional", "other", "NR",
]


class _CloudProvidersSel(_MultiSelection):
    value: _CLOUD_PROVIDERS


class CloudProvidersSupported(_MultiCode):
    """5.2 cloud_providers_supported (multi-select)."""
    selections: list[_CloudProvidersSel] = Field(default_factory=list)


_AUTH_MECHANISM = Literal[
    "api_token", "oauth2_oidc", "cloud_iam", "workspace_credentials",
    "ssh_key", "mtls_client_cert", "jwt_signed_token", "kerberos",
    "none_anonymous", "other", "NR",
]


class _AuthMechanismSel(_MultiSelection):
    value: _AUTH_MECHANISM


class AuthenticationMechanism(_MultiCode):
    """5.3 authentication_mechanism (multi-select)."""
    selections: list[_AuthMechanismSel] = Field(default_factory=list)


_COMMUNICATION_PROTOCOL = Literal[
    "https_rest", "grpc", "websocket", "graphql", "ssh_tunnel",
    "message_queue", "local_ipc", "custom_tcp", "other", "NR",
]


class _CommunicationProtocolSel(_MultiSelection):
    value: _COMMUNICATION_PROTOCOL


class CommunicationProtocol(_MultiCode):
    """5.4 communication_protocol (multi-select)."""
    selections: list[_CommunicationProtocolSel] = Field(default_factory=list)


_JOB_LIFECYCLE = Literal[
    "submit", "queue_status", "cancel", "retrieve_results",
    "job_metadata", "batch_submission", "NR",
]


class _JobLifecycleSel(_MultiSelection):
    value: _JOB_LIFECYCLE


class JobLifecycleSupport(_MultiCode):
    """5.5 job_lifecycle_support (multi-select)."""
    selections: list[_JobLifecycleSel] = Field(default_factory=list)


_EXECUTION_MODE = Literal[
    "synchronous_blocking", "asynchronous", "streaming",
    "interactive_session", "NR",
]


class _ExecutionModeSel(_MultiSelection):
    value: _EXECUTION_MODE


class ExecutionMode(_MultiCode):
    """5.6 execution_mode (multi-select)."""
    selections: list[_ExecutionModeSel] = Field(default_factory=list)


class QaasSection(BaseModel):
    model_config = ConfigDict(extra="ignore")

    remote_hardware_submission: YesNoNR = Field(default_factory=YesNoNR)     # 5.1
    cloud_providers_supported: CloudProvidersSupported = Field(default_factory=CloudProvidersSupported)  # 5.2
    authentication_mechanism: AuthenticationMechanism = Field(default_factory=AuthenticationMechanism)  # 5.3
    communication_protocol: CommunicationProtocol = Field(default_factory=CommunicationProtocol)  # 5.4
    job_lifecycle_support: JobLifecycleSupport = Field(default_factory=JobLifecycleSupport)  # 5.5
    execution_mode: ExecutionMode = Field(default_factory=ExecutionMode)     # 5.6
    results_representation: FreeText = Field(default_factory=FreeText)       # 5.7


# ---------------------------------------------------------------------------
# §VI Interoperability & Portability
# ---------------------------------------------------------------------------

_FRAMEWORK_INTEROP = Literal[
    "Qiskit", "Cirq", "PyQuil", "Q#", "Qibo", "pytket",
    "PennyLane", "ProjectQ", "Braket_SDK", "Strawberry_Fields",
    "other", "NR",
]


class _FrameworkInteropSel(_MultiSelection):
    value: _FRAMEWORK_INTEROP


class FrameworkInterop(_MultiCode):
    """6.2 framework_interop (multi-select). Object-level bridges only —
    text-IR-only sharing goes to ``ir_format_interop`` (6.3)."""
    selections: list[_FrameworkInteropSel] = Field(default_factory=list)


_IR_FORMAT_INTEROP = Literal[
    "OpenQASM2", "OpenQASM3", "QIR", "Quil", "cQASM",
    "Blackbird", "QPY", "other", "NR",
]


class _IrFormatInteropSel(_MultiSelection):
    value: _IR_FORMAT_INTEROP


class IrFormatInterop(_MultiCode):
    """6.3 ir_format_interop (multi-select)."""
    selections: list[_IrFormatInteropSel] = Field(default_factory=list)


class VendorLockInStance(_CodedBase):
    """6.5 vendor_lock_in_stance (single-select coded)."""
    value: Literal[
        "vendor_native_by_design", "vendor_neutral_by_design",
        "bridge_crossing_vendors", "NR",
    ] = "NR"


class InteropSection(BaseModel):
    model_config = ConfigDict(extra="ignore")

    framework_conversion: YesNoNR = Field(default_factory=YesNoNR)           # 6.1
    framework_interop: FrameworkInterop = Field(default_factory=FrameworkInterop)  # 6.2
    ir_format_interop: IrFormatInterop = Field(default_factory=IrFormatInterop)    # 6.3
    backend_agnosticism: YesNoNR = Field(default_factory=YesNoNR)            # 6.4
    vendor_lock_in_stance: VendorLockInStance = Field(default_factory=VendorLockInStance)  # 6.5


# ---------------------------------------------------------------------------
# §VII Execution, Backend & Hybrid Orchestration
# ---------------------------------------------------------------------------

_EXECUTION_TARGETS = Literal[
    "statevector-simulator", "density-matrix-simulator",
    "tensor-network-simulator", "stabilizer-simulator",
    "noisy-simulator", "superconducting-hardware",
    "trapped-ion-hardware", "photonic-hardware",
    "neutral-atom-hardware", "analog-hardware", "other", "NR",
]


class _ExecutionTargetsSel(_MultiSelection):
    value: _EXECUTION_TARGETS


class ExecutionTargets(_MultiCode):
    """7.1 execution_targets (multi-select)."""
    selections: list[_ExecutionTargetsSel] = Field(default_factory=list)


_SIMULATOR_BACKENDS = Literal[
    "CPU_single", "CPU_multi_threaded", "CPU_distributed",
    "GPU_single", "GPU_multi", "TPU", "NR",
]


class _SimulatorBackendsSel(_MultiSelection):
    value: _SIMULATOR_BACKENDS


class SimulatorBackends(_MultiCode):
    """7.2 simulator_backends (multi-select — fixed enum, unlike the lang project)."""
    selections: list[_SimulatorBackendsSel] = Field(default_factory=list)


_PARALLELISM_STRATEGY = Literal[
    "multi_threading", "multi_processing", "distributed_nodes",
    "GPU_acceleration", "vectorization",
    "gate_level_parallelism", "circuit_level_parallelism", "NR",
]


class _ParallelismStrategySel(_MultiSelection):
    value: _PARALLELISM_STRATEGY


class ParallelismStrategy(_MultiCode):
    """7.5 parallelism_strategy (multi-select)."""
    selections: list[_ParallelismStrategySel] = Field(default_factory=list)


class ExecutionSection(BaseModel):
    model_config = ConfigDict(extra="ignore")

    execution_targets: ExecutionTargets = Field(default_factory=ExecutionTargets)  # 7.1
    simulator_backends: SimulatorBackends = Field(default_factory=SimulatorBackends)  # 7.2
    hybrid_orchestration_support: YesNoNR = Field(default_factory=YesNoNR)   # 7.3
    orchestration_mechanism: FreeText = Field(default_factory=FreeText)      # 7.4
    parallelism_strategy: ParallelismStrategy = Field(default_factory=ParallelismStrategy)  # 7.5


# ---------------------------------------------------------------------------
# §VIII Evaluation
# ---------------------------------------------------------------------------

_EVALUATION_METHOD = Literal[
    "quantitative_benchmark", "case_study", "comparative_study",
    "proof_of_concept_demo", "qualitative_only",
    "formal_analysis", "NR",
]


class _EvaluationMethodSel(_MultiSelection):
    value: _EVALUATION_METHOD


class EvaluationMethod(_MultiCode):
    """8.1 evaluation_method (multi-select)."""
    selections: list[_EvaluationMethodSel] = Field(default_factory=list)


_EVALUATION_PLATFORM = Literal[
    "classical_simulator", "real_quantum_hardware",
    "mathematical_analysis", "NR",
]


class _EvaluationPlatformSel(_MultiSelection):
    value: _EVALUATION_PLATFORM


class EvaluationPlatform(_MultiCode):
    """8.2 evaluation_platform (multi-select). No ``both`` value — code
    ``classical_simulator`` + ``real_quantum_hardware`` as two selections
    when both apply."""
    selections: list[_EvaluationPlatformSel] = Field(default_factory=list)


_METRICS_REPORTED = Literal[
    "execution_time", "circuit_depth", "gate_count", "qubit_count",
    "T_count", "memory_usage", "fidelity", "quantum_volume",
    "scalability-curve", "speedup", "correctness-verification",
    "other", "NR",
]


class _MetricsReportedSel(_MultiSelection):
    value: _METRICS_REPORTED


class MetricsReported(_MultiCode):
    """8.4 metrics_reported (multi-select)."""
    selections: list[_MetricsReportedSel] = Field(default_factory=list)


_REPRODUCIBILITY_ARTIFACTS = Literal[
    "source-code-released", "benchmark-scripts-released",
    "datasets-released", "NR",
]


class _ReproducibilityArtifactsSel(_MultiSelection):
    value: _REPRODUCIBILITY_ARTIFACTS


class ReproducibilityArtifacts(_MultiCode):
    """8.6 reproducibility_artifacts (multi-select)."""
    selections: list[_ReproducibilityArtifactsSel] = Field(default_factory=list)


class EvaluationSection(BaseModel):
    model_config = ConfigDict(extra="ignore")

    evaluation_method: EvaluationMethod = Field(default_factory=EvaluationMethod)  # 8.1
    evaluation_platform: EvaluationPlatform = Field(default_factory=EvaluationPlatform)  # 8.2
    baselines_compared: FreeText = Field(default_factory=FreeText)           # 8.3
    metrics_reported: MetricsReported = Field(default_factory=MetricsReported)  # 8.4
    largest_circuit_reported: FreeText = Field(default_factory=FreeText)     # 8.5
    reproducibility_artifacts: ReproducibilityArtifacts = Field(default_factory=ReproducibilityArtifacts)  # 8.6


# ---------------------------------------------------------------------------
# §IX Trade-offs & Limitations
# ---------------------------------------------------------------------------

class LimitationsSection(BaseModel):
    model_config = ConfigDict(extra="ignore")

    stated_trade_offs: FreeText = Field(default_factory=FreeText)            # 9.1
    acknowledged_limitations: FreeText = Field(default_factory=FreeText)     # 9.2
    scalability_boundary: FreeText = Field(default_factory=FreeText)         # 9.3


# ---------------------------------------------------------------------------
# Assembled records
# ---------------------------------------------------------------------------

class FullExtraction(BaseModel):
    """One-shot merged target used by ``extract_merged``."""
    model_config = ConfigDict(extra="ignore")

    identity: IdentitySection = Field(default_factory=IdentitySection)
    classification: ClassificationSection = Field(default_factory=ClassificationSection)
    implementation: ImplementationSection = Field(default_factory=ImplementationSection)
    ir_compilation: IrCompilationSection = Field(default_factory=IrCompilationSection)
    qaas: QaasSection = Field(default_factory=QaasSection)
    interop: InteropSection = Field(default_factory=InteropSection)
    execution: ExecutionSection = Field(default_factory=ExecutionSection)
    evaluation: EvaluationSection = Field(default_factory=EvaluationSection)
    limitations: LimitationsSection = Field(default_factory=LimitationsSection)


class LibraryRecord(FullExtraction):
    """The persisted per-paper record (JSON on disk, row(s) in the workbook)."""
    library_id: str
    source_path: str
    needs_review: bool = False
    validation_errors: list[dict] = Field(default_factory=list)
    parse_failures: dict[str, str] = Field(default_factory=dict)
    retry_counts: dict[str, int] = Field(default_factory=dict)
    reanchor_dropped: int = 0
    extraction_ts: datetime = Field(default_factory=datetime.utcnow)


# ---------------------------------------------------------------------------
# empty_* factories — used by extractors.py on parse failure
# ---------------------------------------------------------------------------

def empty_identity() -> IdentitySection:               return IdentitySection()
def empty_classification() -> ClassificationSection:   return ClassificationSection()
def empty_implementation() -> ImplementationSection:   return ImplementationSection()
def empty_ir_compilation() -> IrCompilationSection:    return IrCompilationSection()
def empty_qaas() -> QaasSection:                       return QaasSection()
def empty_interop() -> InteropSection:                 return InteropSection()
def empty_execution() -> ExecutionSection:             return ExecutionSection()
def empty_evaluation() -> EvaluationSection:           return EvaluationSection()
def empty_limitations() -> LimitationsSection:         return LimitationsSection()


EMPTY_FACTORIES = {
    "identity":       empty_identity,
    "classification": empty_classification,
    "implementation": empty_implementation,
    "ir_compilation": empty_ir_compilation,
    "qaas":           empty_qaas,
    "interop":        empty_interop,
    "execution":      empty_execution,
    "evaluation":     empty_evaluation,
    "limitations":    empty_limitations,
}


__all__ = [
    # wrappers
    "EvidenceRef", "YesNoNR", "FreeText",
    # per-field models
    "LibraryRole", "ProblemAddressed", "TargetUser",
    "InputRepresentation", "AbstractionLevel",
    "IrStructure", "IrInfrastructure", "IrLevels",
    "OptimizationTechniques", "OptimizationObjectives", "SynthesisCapabilities",
    "CloudProvidersSupported", "AuthenticationMechanism", "CommunicationProtocol",
    "JobLifecycleSupport", "ExecutionMode",
    "FrameworkInterop", "IrFormatInterop", "VendorLockInStance",
    "ExecutionTargets", "SimulatorBackends", "ParallelismStrategy",
    "EvaluationMethod", "EvaluationPlatform", "MetricsReported",
    "ReproducibilityArtifacts",
    # sections
    "IdentitySection", "ClassificationSection", "ImplementationSection",
    "IrCompilationSection", "QaasSection", "InteropSection",
    "ExecutionSection", "EvaluationSection", "LimitationsSection",
    # merged / record
    "FullExtraction", "LibraryRecord",
    # factories
    "EMPTY_FACTORIES",
    "empty_identity", "empty_classification", "empty_implementation",
    "empty_ir_compilation", "empty_qaas", "empty_interop",
    "empty_execution", "empty_evaluation", "empty_limitations",
]
