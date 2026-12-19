"""Deterministic cross-record semantic validation for RP-07 Phase 4E.

This validator is intentionally report-only. It never mutates or repairs events.
"""
from __future__ import annotations

import argparse
import json
import sys
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

try:
    import jsonschema
except ImportError:
    print("SEMANTIC_VALIDATION_BLOCKED: jsonschema dependency missing")
    raise SystemExit(2)

ROOT = Path(__file__).resolve().parents[2]
SCHEMA_PATH = ROOT / "docs" / "04_SCHEMAS" / "CISD_EVENT_CONTRACTS.schema.json"
DEFAULT_BUNDLE = Path(__file__).resolve().parent / "semantic_smoke_bundle.json"
VALIDATOR_NAME = "QUANTFORGE_CISD_RP07_PHASE_4E"
VALIDATOR_VERSION = "0.1.0"

# Closed registry: event type -> (payload domain identifier, typed reference type).
RECORD_REGISTRY = {
    "SOURCE_CANDLE_REVISION": ("candle_revision_id", "SOURCE_CANDLE_REVISION"),
    "SOURCE_CORRECTION": ("correction_record_id", "SOURCE_CORRECTION"),
    "SWING_CONFIRMATION": ("swing_id", "SWING_CONFIRMATION"),
    "STRUCTURAL_BREAK": ("structural_break_id", "STRUCTURAL_BREAK"),
    "STRUCTURAL_TRANSITION_SNAPSHOT": ("transition_snapshot_id", "STRUCTURAL_TRANSITION_SNAPSHOT"),
    "BOS_ROLE": ("bos_role_id", "BOS_ROLE"),
    "MSS_CANDIDATE": ("mss_candidate_id", "MSS_CANDIDATE"),
    "MSS_ROLE_ACCEPTED": ("mss_role_id", "MSS_ROLE_ACCEPTED"),
    "CONSUMPTION_RECORDED": ("consumption_record_id", "CONSUMPTION_RECORDED"),
    "LIFECYCLE_TRANSITION": ("lifecycle_record_id", "LIFECYCLE_TRANSITION"),
    "FRESHNESS_ASSESSMENT": ("freshness_assessment_id", "FRESHNESS_ASSESSMENT"),
    "CONSUMER_ELIGIBILITY_DECISION": ("eligibility_decision_id", "CONSUMER_ELIGIBILITY_DECISION"),
    "DEPENDENCY_EDGE_RECORDED": ("dependency_edge_id", "DEPENDENCY_EDGE_RECORDED"),
    "INVALIDATION_RECORDED": ("invalidation_record_id", "INVALIDATION_RECORDED"),
    "REEVALUATION_RECORDED": ("reevaluation_record_id", "REEVALUATION_RECORDED"),
    "REPLAY_MANIFEST": ("replay_manifest_id", "REPLAY_MANIFEST"),
}


def reject_duplicate_pairs(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"DUPLICATE_JSON_MEMBER:{key}")
        result[key] = value
    return result


def parse_json_strict(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=reject_duplicate_pairs,
                      parse_constant=lambda value: (_ for _ in ()).throw(ValueError(f"NON_FINITE_NUMBER:{value}")))


def parse_time(value: Any) -> datetime | None:
    if not isinstance(value, str) or not value.endswith("Z"):
        return None
    try:
        parsed = datetime.fromisoformat(value[:-1] + "+00:00")
    except ValueError:
        return None
    if parsed.tzinfo is None or parsed.utcoffset() != timezone.utc.utcoffset(parsed):
        return None
    return parsed


def stable_event_text(event: dict[str, Any]) -> str:
    return json.dumps(event, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False)


class SemanticValidator:
    def __init__(self, bundle: dict[str, Any], schema: dict[str, Any]):
        self.bundle = bundle
        self.schema = schema
        self.findings: list[dict[str, Any]] = []
        self.events = bundle.get("events", []) if isinstance(bundle, dict) else []
        self.by_event: dict[str, dict[str, Any]] = {}
        self.by_typed: dict[tuple[str, str, str], dict[str, Any]] = {}
        self.by_record_global: dict[tuple[str, str], list[dict[str, Any]]] = defaultdict(list)
        self.by_edge: dict[tuple[str, str], dict[str, Any]] = {}
        self.by_lifecycle: dict[tuple[str, str], dict[str, Any]] = {}
        self.by_freshness: dict[tuple[str, str], dict[str, Any]] = {}
        self.by_invalidation: dict[tuple[str, str], dict[str, Any]] = {}
        self.by_manifest: dict[tuple[str, str], dict[str, Any]] = {}

    def add(self, code: str, event: dict[str, Any] | None, message: str, path: str = "") -> None:
        env = event.get("envelope", {}) if isinstance(event, dict) else {}
        self.findings.append({
            "severity": "ERROR",
            "code": code,
            "event_id": env.get("event_id", ""),
            "path": path,
            "message": message,
        })

    @staticmethod
    def env(event: dict[str, Any]) -> dict[str, Any]:
        return event.get("envelope", {})

    @staticmethod
    def payload(event: dict[str, Any]) -> dict[str, Any]:
        return event.get("payload", {})

    @staticmethod
    def dataset(event: dict[str, Any]) -> str:
        return SemanticValidator.env(event).get("dataset_lineage_id", "")

    @staticmethod
    def event_type(event: dict[str, Any]) -> str:
        return SemanticValidator.env(event).get("event_type", "")

    @staticmethod
    def record_id(event: dict[str, Any]) -> str:
        entry = RECORD_REGISTRY.get(SemanticValidator.event_type(event))
        return SemanticValidator.payload(event).get(entry[0], "") if entry else ""

    def schema_gate(self) -> bool:
        validator_type = jsonschema.validators.validator_for(self.schema)
        validator_type.check_schema(self.schema)
        validator = validator_type(self.schema, format_checker=jsonschema.FormatChecker())
        valid = True
        for index, event in enumerate(self.events):
            errors = list(validator.iter_errors(event))
            if errors:
                valid = False
                for error in sorted(errors, key=lambda item: list(item.path)):
                    self.add("SCHEMA_PREREQUISITE_FAILED", event, error.message,
                             f"/events/{index}/" + "/".join(map(str, error.path)))
        return valid

    def build_indexes(self) -> None:
        for event in self.events:
            if not isinstance(event, dict) or not isinstance(event.get("envelope"), dict):
                self.add("EVENT_ENVELOPE_MALFORMED", event, "Event or envelope is not an object.")
                continue
            env = self.env(event)
            event_id = env.get("event_id", "")
            event_type = self.event_type(event)
            dataset = self.dataset(event)
            if not event_id or not event_type or not dataset:
                self.add("EVENT_INDEX_KEY_MISSING", event, "event_id, event_type and dataset_lineage_id are required for semantic indexing.")
                continue
            previous = self.by_event.get(event_id)
            if previous is not None:
                if stable_event_text(previous) != stable_event_text(event):
                    self.add("DUPLICATE_EVENT_ID_CONFLICT", event, f"event_id {event_id} has conflicting immutable content.")
                else:
                    # Exact byte-equivalent delivery is idempotent; retain the first indexed copy.
                    continue
            else:
                self.by_event[event_id] = event

            registry = RECORD_REGISTRY.get(event_type)
            if registry:
                record_id = self.record_id(event)
                if not record_id:
                    self.add("DOMAIN_RECORD_ID_MISSING", event, f"{event_type} has no {registry[0]}.")
                    continue
                typed_key = (dataset, registry[1], record_id)
                prior = self.by_typed.get(typed_key)
                if prior is not None:
                    code = "DUPLICATE_DOMAIN_RECORD_ID_CONFLICT"
                    self.add(code, event, f"{registry[1]}:{record_id} is duplicated in dataset {dataset}.")
                else:
                    self.by_typed[typed_key] = event
                self.by_record_global[(registry[1], record_id)].append(event)
                special = {
                    "DEPENDENCY_EDGE_RECORDED": self.by_edge,
                    "LIFECYCLE_TRANSITION": self.by_lifecycle,
                    "FRESHNESS_ASSESSMENT": self.by_freshness,
                    "INVALIDATION_RECORDED": self.by_invalidation,
                    "REPLAY_MANIFEST": self.by_manifest,
                }.get(event_type)
                if special is not None:
                    special[(dataset, record_id)] = event

    def resolve_ref(self, ref: Any, dataset: str, event: dict[str, Any], path: str) -> dict[str, Any] | None:
        if not isinstance(ref, dict):
            self.add("REFERENCE_NOT_FOUND", event, "Typed reference is not an object.", path)
            return None
        record_type, record_id = ref.get("record_type"), ref.get("record_id")
        if not isinstance(record_type, str) or not isinstance(record_id, str):
            self.add("REFERENCE_NOT_FOUND", event, "Typed reference requires record_type and record_id.", path)
            return None
        matches = self.by_record_global.get((record_type, record_id), [])
        local_matches = [candidate for candidate in matches if self.dataset(candidate) == dataset]
        if len(local_matches) > 1:
            self.add("REFERENCE_AMBIGUOUS", event, f"{record_type}:{record_id} has multiple records in dataset {dataset}.", path)
            return None
        target = self.by_typed.get((dataset, record_type, record_id))
        if target is not None:
            return target
        if matches:
            self.add("CROSS_DATASET_REFERENCE", event, f"{record_type}:{record_id} exists, but not in dataset {dataset}.", path)
        elif any(key[1] == record_id for key in self.by_record_global):
            self.add("REFERENCE_TYPE_MISMATCH", event, f"Record ID {record_id} exists under a different record_type.", path)
        else:
            self.add("REFERENCE_NOT_FOUND", event, f"{record_type}:{record_id} does not resolve in dataset {dataset}.", path)
        return None

    def validate_temporal(self) -> None:
        for event in self.events:
            env = self.env(event)
            event_id = env.get("event_id", "")
            recorded = parse_time(env.get("recorded_at"))
            available = parse_time(env.get("availability_time"))
            basis = env.get("availability_basis")
            if recorded is None:
                self.add("INVALID_CANONICAL_TIMESTAMP", event, "recorded_at must be a valid canonical UTC timestamp ending in Z.", "/envelope/recorded_at")
            if basis == "UNKNOWN":
                if "availability_time" in env:
                    self.add("UNKNOWN_AVAILABILITY_USED", event, "UNKNOWN availability must not carry availability_time.", "/envelope/availability_time")
            elif available is None:
                self.add("INVALID_CANONICAL_TIMESTAMP", event, "Known availability requires a valid canonical UTC availability_time.", "/envelope/availability_time")
            elif recorded is not None and recorded < available:
                self.add("RECORDED_BEFORE_AVAILABLE", event, "recorded_at precedes availability_time.", "/envelope/recorded_at")

            payload = self.payload(event)
            cutoff_fields = ("evaluation_cutoff",)
            for field in cutoff_fields:
                if field in payload and parse_time(payload[field]) is None:
                    self.add("INVALID_CANONICAL_TIMESTAMP", event, f"{field} must be canonical UTC.", f"/payload/{field}")

        # Evidence references are checked in the consumer-specific routines below.

    def evidence_event(self, event_id: str, dataset: str, owner: dict[str, Any], cutoff: datetime, path: str) -> dict[str, Any] | None:
        evidence = self.by_event.get(event_id)
        if evidence is None:
            self.add("REFERENCE_NOT_FOUND", owner, f"Evidence event {event_id} does not exist.", path)
            return None
        if self.dataset(evidence) != dataset:
            self.add("CROSS_DATASET_REFERENCE", owner, f"Evidence event {event_id} belongs to another dataset.", path)
            return None
        env = self.env(evidence)
        if env.get("availability_basis") == "UNKNOWN":
            self.add("UNKNOWN_AVAILABILITY_USED", owner, f"Evidence event {event_id} has UNKNOWN availability.", path)
            return None
        available = parse_time(env.get("availability_time"))
        if available is None or available > cutoff:
            self.add("EVIDENCE_AFTER_EVALUATION_CUTOFF", owner, f"Evidence event {event_id} was not available by cutoff.", path)
            return None
        return evidence

    def validate_lifecycle(self) -> None:
        transitions = [e for e in self.events if self.event_type(e) == "LIFECYCLE_TRANSITION"]
        by_id = {(self.dataset(e), self.payload(e).get("lifecycle_record_id")): e for e in transitions}
        successor_count: dict[tuple[str, str], int] = defaultdict(int)
        for event in transitions:
            p, ds = self.payload(event), self.dataset(event)
            self.resolve_ref(p.get("subject_ref"), ds, event, "/payload/subject_ref")
            predecessor_id = p.get("predecessor_lifecycle_record_id")
            if predecessor_id:
                predecessor = by_id.get((ds, predecessor_id))
                if predecessor is None:
                    self.add("LIFECYCLE_PREDECESSOR_MISMATCH", event, "Predecessor lifecycle record does not resolve in this dataset.", "/payload/predecessor_lifecycle_record_id")
                    continue
                pp = self.payload(predecessor)
                if pp.get("subject_ref") != p.get("subject_ref") or pp.get("to_state") != p.get("from_state"):
                    self.add("LIFECYCLE_PREDECESSOR_MISMATCH", event, "Predecessor subject or state does not match the current transition.")
                pt, ct = parse_time(pp.get("transition_time")), parse_time(p.get("transition_time"))
                if pt is None or ct is None or ct <= pt:
                    self.add("LIFECYCLE_PREDECESSOR_MISMATCH", event, "Lifecycle transition time must be strictly later than its predecessor.")
                successor_count[(ds, predecessor_id)] += 1
        for (ds, predecessor_id), count in successor_count.items():
            if count > 1:
                self.add("LIFECYCLE_CHAIN_BRANCH", by_id[(ds, predecessor_id)], "Lifecycle predecessor chain branches.")

        predecessor_map = {
            key: self.payload(event).get("predecessor_lifecycle_record_id")
            for key, event in by_id.items()
            if self.payload(event).get("predecessor_lifecycle_record_id")
        }
        completed: set[tuple[str, str]] = set()
        for start in sorted(predecessor_map):
            chain: set[tuple[str, str]] = set()
            current = start
            while current in predecessor_map:
                if current in chain:
                    self.add("LIFECYCLE_CHAIN_CYCLE", by_id.get(current), "Lifecycle predecessor chain contains a cycle.")
                    break
                if current in completed:
                    break
                chain.add(current)
                current = (current[0], predecessor_map[current])
            completed.update(chain)

        for event in transitions:
            p, ds = self.payload(event), self.dataset(event)
            if p.get("to_state") == "INVALIDATED":
                matching = any(
                    self.event_type(candidate) == "INVALIDATION_RECORDED"
                    and self.dataset(candidate) == ds
                    and self.payload(candidate).get("target_ref") == p.get("subject_ref")
                    for candidate in self.events
                )
                if not matching:
                    self.add("LIFECYCLE_INVALIDATION_WITHOUT_CAUSE", event, "INVALIDATED lifecycle state requires a matching causal invalidation record.")

    def validate_freshness_and_eligibility(self) -> None:
        for event in self.events:
            typ, p, ds = self.event_type(event), self.payload(event), self.dataset(event)
            if typ == "FRESHNESS_ASSESSMENT":
                self.resolve_ref(p.get("subject_ref"), ds, event, "/payload/subject_ref")
                cutoff = parse_time(p.get("evaluation_cutoff"))
                assessed = parse_time(p.get("assessed_at"))
                if cutoff and assessed and assessed < cutoff:
                    self.add("FRESHNESS_ASSESSMENT_BEFORE_CUTOFF", event, "assessed_at precedes evaluation_cutoff.")
                for i, evidence_id in enumerate(p.get("evidence_event_ids", [])):
                    if cutoff:
                        self.evidence_event(evidence_id, ds, event, cutoff, f"/payload/evidence_event_ids/{i}")
                for i, revision_id in enumerate(p.get("source_revision_ids", [])):
                    revision = self.by_typed.get((ds, "SOURCE_CANDLE_REVISION", revision_id))
                    if revision is None:
                        self.add("REFERENCE_NOT_FOUND", event, f"Source revision {revision_id} does not resolve.", f"/payload/source_revision_ids/{i}")
                if p.get("freshness_state") == "NOT_APPLICABLE" and not p.get("reason_codes"):
                    self.add("FRESHNESS_NOT_APPLICABLE_WITHOUT_REASON", event, "NOT_APPLICABLE requires an explicit reason code.")
            elif typ == "CONSUMER_ELIGIBILITY_DECISION":
                self.resolve_ref(p.get("subject_ref"), ds, event, "/payload/subject_ref")
                cutoff = parse_time(p.get("evaluation_cutoff"))
                invalid_evidence = False
                for i, evidence_id in enumerate(p.get("evidence_event_ids", [])):
                    if cutoff and self.evidence_event(evidence_id, ds, event, cutoff, f"/payload/evidence_event_ids/{i}") is None:
                        invalid_evidence = True
                freshness_states = []
                for i, freshness_id in enumerate(p.get("freshness_assessment_ids", [])):
                    freshness = self.by_freshness.get((ds, freshness_id))
                    if freshness is None:
                        self.add("REFERENCE_NOT_FOUND", event, f"Freshness assessment {freshness_id} does not resolve.", f"/payload/freshness_assessment_ids/{i}")
                        invalid_evidence = True
                        continue
                    fp = self.payload(freshness)
                    if fp.get("subject_ref") != p.get("subject_ref"):
                        self.add("FRESHNESS_CONTEXT_MISMATCH", event, f"Freshness assessment {freshness_id} has a different subject.")
                        invalid_evidence = True
                    freshness_states.append(fp.get("freshness_state"))
                    fcut = parse_time(fp.get("evaluation_cutoff"))
                    if cutoff and (fcut is None or fcut != cutoff):
                        self.add("FRESHNESS_CONTEXT_MISMATCH", event, f"Freshness assessment {freshness_id} has a different evaluation cutoff.")
                        invalid_evidence = True
                if p.get("decision") == "ELIGIBLE" and (invalid_evidence or any(state != "FRESH" for state in freshness_states) or not freshness_states):
                    self.add("ELIGIBLE_WITH_INVALID_EVIDENCE", event, "ELIGIBLE requires resolvable point-in-time evidence and matching FRESH assessments.")

                if cutoff:
                    for inv in self.events:
                        if self.event_type(inv) != "INVALIDATION_RECORDED" or self.dataset(inv) != ds:
                            continue
                        ip = self.payload(inv)
                        if ip.get("target_ref") == p.get("subject_ref"):
                            it = parse_time(ip.get("invalidation_time"))
                            if it and it <= cutoff and p.get("decision") == "ELIGIBLE":
                                self.add("ELIGIBLE_WITH_INVALID_EVIDENCE", event, "Subject was invalidated at or before the eligibility cutoff.")
                                break

    def validate_dependencies(self) -> None:
        graph: dict[tuple[str, str, str], list[tuple[str, str, str]]] = defaultdict(list)
        edge_lookup: dict[tuple[str, str], tuple[tuple[str, str, str], tuple[str, str, str]]] = {}
        for event in self.events:
            if self.event_type(event) != "DEPENDENCY_EDGE_RECORDED":
                continue
            p, ds = self.payload(event), self.dataset(event)
            upstream = self.resolve_ref(p.get("upstream_ref"), ds, event, "/payload/upstream_ref")
            downstream = self.resolve_ref(p.get("downstream_ref"), ds, event, "/payload/downstream_ref")
            if upstream is None or downstream is None:
                continue
            u = (ds, p["upstream_ref"]["record_type"], p["upstream_ref"]["record_id"])
            v = (ds, p["downstream_ref"]["record_type"], p["downstream_ref"]["record_id"])
            if u == v:
                self.add("DEPENDENCY_SELF_EDGE", event, "Dependency edge cannot point to itself.")
            else:
                graph[u].append(v)
                edge_lookup[(ds, p.get("dependency_edge_id", ""))] = (u, v)
            edge_time = parse_time(p.get("edge_recorded_at"))
            downstream_time = parse_time(self.env(downstream).get("availability_time"))
            upstream_time = parse_time(self.env(upstream).get("availability_time"))
            if upstream_time and downstream_time and upstream_time > downstream_time:
                self.add("DEPENDENCY_TEMPORAL_ORDER_INVALID", event, "Upstream evidence became available after the downstream record.")
            if edge_time and upstream_time and edge_time < upstream_time:
                self.add("DEPENDENCY_TEMPORAL_ORDER_INVALID", event, "Dependency edge was recorded before its upstream evidence became available.")
            if edge_time and downstream_time and edge_time > downstream_time:
                self.add("DEPENDENCY_EDGE_AFTER_DOWNSTREAM", event, "Dependency edge was recorded after downstream availability.")

        visiting: set[tuple[str, str, str]] = set()
        visited: set[tuple[str, str, str]] = set()
        def visit(node: tuple[str, str, str]) -> bool:
            if node in visiting:
                return True
            if node in visited:
                return False
            visiting.add(node)
            for child in sorted(graph.get(node, [])):
                if visit(child):
                    return True
            visiting.remove(node)
            visited.add(node)
            return False
        for node in sorted(graph):
            if visit(node):
                self.add("DEPENDENCY_CYCLE", None, "Dependency graph contains a directed cycle.")
                break

        for event in self.events:
            if self.event_type(event) != "INVALIDATION_RECORDED":
                continue
            p, ds = self.payload(event), self.dataset(event)
            cause = p.get("cause_ref", {})
            target = p.get("target_ref", {})
            self.resolve_ref(cause, ds, event, "/payload/cause_ref")
            self.resolve_ref(target, ds, event, "/payload/target_ref")
            current = (ds, cause.get("record_type", ""), cause.get("record_id", ""))
            target_node = (ds, target.get("record_type", ""), target.get("record_id", ""))
            seen_nodes = {current}
            seen_edges = set()
            for i, edge_id in enumerate(p.get("dependency_edge_ids", [])):
                edge = edge_lookup.get((ds, edge_id))
                if edge is None:
                    self.add("DEPENDENCY_PATH_INVALID", event, f"Dependency edge {edge_id} does not resolve.", f"/payload/dependency_edge_ids/{i}")
                    current = None
                    break
                if edge_id in seen_edges or edge[0] != current:
                    self.add("DEPENDENCY_PATH_INVALID", event, "Invalidation edges are not a simple ordered directed path.", f"/payload/dependency_edge_ids/{i}")
                    current = None
                    break
                seen_edges.add(edge_id)
                current = edge[1]
                if current in seen_nodes:
                    self.add("DEPENDENCY_PATH_INVALID", event, "Invalidation path repeats a node.", f"/payload/dependency_edge_ids/{i}")
                    current = None
                    break
                seen_nodes.add(current)
            if current is not None and current != target_node:
                self.add("DEPENDENCY_PATH_INVALID", event, "Invalidation path does not terminate at target_ref.")

    def validate_reevaluation(self) -> None:
        for event in self.events:
            if self.event_type(event) != "REEVALUATION_RECORDED":
                continue
            p, ds = self.payload(event), self.dataset(event)
            trigger_id = p.get("trigger_event_id")
            trigger = self.by_event.get(trigger_id)
            if trigger is None:
                self.add("REFERENCE_NOT_FOUND", event, f"Reevaluation trigger {trigger_id} does not resolve.")
            elif self.dataset(trigger) != ds and self.event_type(trigger) != "SOURCE_CORRECTION":
                self.add("CROSS_DATASET_REFERENCE", event, "Reevaluation trigger belongs to another dataset and is not a correction trigger.")
            for field in ("target_refs", "prior_result_refs", "resulting_record_refs"):
                for i, ref in enumerate(p.get(field, [])):
                    self.resolve_ref(ref, ds, event, f"/payload/{field}/{i}")
            target_set = {json.dumps(x, sort_keys=True) for x in p.get("target_refs", [])}
            for i, invalidation_id in enumerate(p.get("invalidation_record_ids", [])):
                inv = self.by_invalidation.get((ds, invalidation_id))
                if inv is None:
                    self.add("REFERENCE_NOT_FOUND", event, f"Invalidation {invalidation_id} does not resolve.", f"/payload/invalidation_record_ids/{i}")
                elif json.dumps(self.payload(inv).get("target_ref"), sort_keys=True) not in target_set:
                    self.add("REEVALUATION_TARGET_MISMATCH", event, f"Invalidation {invalidation_id} target is not in target_refs.")

    def validate_replay(self) -> None:
        for event in self.events:
            env, typ, p = self.env(event), self.event_type(event), self.payload(event)
            if typ == "REPLAY_MANIFEST":
                ds = self.dataset(event)
                output = p.get("output_dataset_lineage_id")
                if output != ds:
                    self.add("REPLAY_MANIFEST_MISMATCH", event, "Manifest envelope dataset lineage must equal output_dataset_lineage_id.")
                if p.get("replay_mode") == "CORRECTED_DATASET":
                    if output in p.get("input_dataset_lineage_ids", []):
                        self.add("CORRECTED_REPLAY_LINEAGE_NOT_ISOLATED", event, "Corrected output lineage must differ from all input lineages.")
                    for i, correction_id in enumerate(p.get("correction_event_ids", [])):
                        correction = self.by_event.get(correction_id)
                        if correction is None or self.event_type(correction) != "SOURCE_CORRECTION":
                            self.add("REPLAY_MANIFEST_MISMATCH", event, f"Correction event {correction_id} does not resolve to SOURCE_CORRECTION.", f"/payload/correction_event_ids/{i}")
                        elif self.dataset(correction) not in p.get("input_dataset_lineage_ids", []):
                            self.add("REPLAY_MANIFEST_MISMATCH", event, f"Correction event {correction_id} is outside the manifest input lineage set.", f"/payload/correction_event_ids/{i}")
                elif p.get("replay_mode") == "AS_KNOWN_AT_TIME" and p.get("correction_event_ids"):
                    self.add("REPLAY_MANIFEST_MISMATCH", event, "AS_KNOWN_AT_TIME cannot contain correction_event_ids.")
            manifest_id = env.get("replay_manifest_id")
            if manifest_id:
                manifest = self.by_manifest.get((self.dataset(event), manifest_id))
                if manifest is None:
                    self.add("REPLAY_MANIFEST_MISMATCH", event, f"Replay manifest {manifest_id} does not resolve in the same dataset.")
                elif self.dataset(event) != self.payload(manifest).get("output_dataset_lineage_id"):
                    self.add("REPLAY_MANIFEST_MISMATCH", event, "Replay-derived event does not use manifest output lineage.")

    def run(self) -> dict[str, Any]:
        schema_ok = self.schema_gate()
        if schema_ok:
            self.build_indexes()
            self.validate_temporal()
            self.validate_lifecycle()
            self.validate_freshness_and_eligibility()
            self.validate_dependencies()
            self.validate_reevaluation()
            self.validate_replay()
        self.findings.sort(key=lambda f: (f["code"], f["event_id"], f["path"], f["message"]))
        counts: dict[str, int] = defaultdict(int)
        for event in self.events:
            counts[self.event_type(event) or "UNKNOWN"] += 1
        status = "SEMANTIC_VALIDATION_PASSED" if schema_ok and not self.findings else (
            "SEMANTIC_VALIDATION_FAILED" if schema_ok else "SEMANTIC_VALIDATION_BLOCKED"
        )
        return {
            "validator": VALIDATOR_NAME,
            "validator_version": VALIDATOR_VERSION,
            "bundle_id": self.bundle.get("bundle_id", "") if isinstance(self.bundle, dict) else "",
            "bundle_version": self.bundle.get("bundle_version", "") if isinstance(self.bundle, dict) else "",
            "schema_prerequisite": "PASSED" if schema_ok else "FAILED",
            "event_count": len(self.events),
            "event_type_counts": dict(sorted(counts.items())),
            "checked_invariant_families": [
                "identity_indexes", "typed_references", "temporal_availability",
                "lifecycle_chains", "freshness_and_eligibility", "dependency_dag",
                "invalidation_paths", "reevaluation", "replay_lineage"
            ] if schema_ok else [],
            "finding_count": len(self.findings),
            "findings": self.findings,
            "status": status,
        }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bundle", type=Path, default=DEFAULT_BUNDLE)
    parser.add_argument("--report", type=Path)
    args = parser.parse_args()
    try:
        bundle = parse_json_strict(args.bundle)
        schema = parse_json_strict(SCHEMA_PATH)
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"SEMANTIC_VALIDATION_BLOCKED: input parsing failed: {exc}")
        return 2
    if not isinstance(bundle, dict) or not isinstance(bundle.get("events"), list):
        print("SEMANTIC_VALIDATION_BLOCKED: bundle must be an object with an events array.")
        return 2

    report = SemanticValidator(bundle, schema).run()
    rendered = json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True)
    print(rendered)
    if args.report:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(rendered + "\n", encoding="utf-8")
    return 0 if report["status"] == "SEMANTIC_VALIDATION_PASSED" else (2 if report["status"] == "SEMANTIC_VALIDATION_BLOCKED" else 1)


if __name__ == "__main__":
    raise SystemExit(main())
