"""RP-07 Phase 5B6 Increment 2: evidence integrity and typed linking."""
from __future__ import annotations
import hashlib
import re
from dataclasses import dataclass
from typing import Any, Mapping, Sequence
try:
    from evidence_hash_contract import EvidenceHashError, HASH_RECIPE_VERSION, RECIPES, verify_record_content_hash
except ImportError:
    from .evidence_hash_contract import EvidenceHashError, HASH_RECIPE_VERSION, RECIPES, verify_record_content_hash

HEX = re.compile(r"^[0-9a-f]{64}$")
IDS = {
 "SOURCE_OBSERVATION":("observation_id",None),
 "SOURCE_CAPABILITY_PROFILE":("profile_id","profile_version"),
 "SOURCE_ADMISSION_ASSESSMENT":("assessment_id",None),
 "SOURCE_SYNCHRONIZATION_ASSESSMENT":("assessment_id",None),
 "REGISTRY_ARTIFACT":("artifact_id","artifact_version"),
 "DATASET_MANIFEST":("manifest_id","manifest_version"),
 "SOURCE_REVISION_INDEX":("index_id","index_version"),
 "COVERAGE_LEDGER":("ledger_id","ledger_version"),
 "VALIDATION_CONTEXT":("context_id",None),
 "VALIDATION_CONTEXT_REQUEST":("context_request_id",None),
 "SOURCE_CANDLE_REVISION":("record_id",None),
}
@dataclass(frozen=True, order=True)
class IntegrityFinding:
    code: str
    path: str
    detail: str
@dataclass(frozen=True)
class IntegrityReport:
    status: str
    verified_record_count: int
    verified_raw_payload_count: int
    findings: tuple[IntegrityFinding,...]
def F(code,path,detail): return IntegrityFinding(code,path,detail)
def identity(t,r):
    a,v=IDS[t]; return (t,str(r[a]),str(r[v]) if v and r.get(v) is not None else None)
def resolve(ref, typ, store, findings, path, idf, vf=None, typef="record_type", typevalue=None, hashed=True, target_vf=None):
    if not isinstance(ref,Mapping):
        findings.append(F("REFERENCE_SHAPE_INVALID",path,"Typed reference must be an object.")); return None
    if typef and ref.get(typef)!=(typevalue or typ):
        findings.append(F("REFERENCE_TYPE_MISMATCH",path,f"Expected {typevalue or typ}; got {ref.get(typef)!r}.")); return None
    rid=ref.get(idf); ver=ref.get(vf) if vf else None
    if not isinstance(rid,str) or not rid:
        findings.append(F("REFERENCE_ID_INVALID",path,f"{idf} is missing or invalid.")); return None
    candidates=[item for (t,k,_),items in store.items() if t==typ and k==rid for item in items]
    if vf and ver is not None: candidates=[x for x in candidates if str(x.get(target_vf or vf))==str(ver)]
    if not candidates:
        other=any(k[1]==rid and vals for k,vals in store.items())
        findings.append(F("REFERENCE_TYPE_MISMATCH" if other else "REFERENCE_UNRESOLVED",path,f"No {typ} record resolves {rid!r}.")); return None
    if len(candidates)!=1:
        findings.append(F("REFERENCE_AMBIGUOUS",path,f"{len(candidates)} records match {typ}:{rid}.")); return None
    target=candidates[0]
    if vf and ver is not None and str(target.get(target_vf or vf))!=str(ver):
        findings.append(F("REFERENCE_VERSION_MISMATCH",path,"Referenced version differs.")); return None
    if hashed:
        if "hash_recipe_version" in ref and ref.get("hash_recipe_version") != HASH_RECIPE_VERSION:
            findings.append(F("REFERENCE_HASH_RECIPE_UNSUPPORTED",path,"Reference hash recipe version is not supported."))
            return None
        h=ref.get("content_hash")
        if not isinstance(h,str) or not HEX.fullmatch(h):
            findings.append(F("REFERENCE_HASH_INVALID",path,"Reference content_hash is not lowercase SHA-256.")); return None
        if h!=target.get("content_hash"):
            findings.append(F("REFERENCE_HASH_MISMATCH",path,"Reference content_hash differs from target.")); return None
    return target
def profile_ref(ref,store,findings,path):
    return resolve(ref,"SOURCE_CAPABILITY_PROFILE",store,findings,path,"profile_id","profile_version",None)
def registry_ref(ref,arttype,store,findings,path):
    x=resolve(ref,"REGISTRY_ARTIFACT",store,findings,path,"artifact_id","artifact_version","artifact_type",arttype)
    if x and x.get("artifact_type")!=arttype:
        findings.append(F("REFERENCE_TYPE_MISMATCH",path,"Registry artifact family differs.")); return None
    return x
def policy_ref(ref,family,store,findings,path):
    x=resolve(ref,"REGISTRY_ARTIFACT",store,findings,path,"policy_id","policy_version","policy_family",family,target_vf="artifact_version")
    if x:
        body=x.get("artifact_body")
        if x.get("artifact_type")!="POLICY" or not isinstance(body,Mapping) or body.get("policy_family")!=family:
            findings.append(F("POLICY_FAMILY_MISMATCH",path,"Policy artifact/body family mismatch.")); return None
    return x
def scope_equal(a,b,fields,findings,path):
    for f in fields:
        if a.get(f)!=b.get(f): findings.append(F("CROSS_RECORD_SCOPE_MISMATCH",path+"."+f,f"Linked records disagree on {f}."))
def profile_scope(p,feed,instrument,tf,findings,path):
    if p.get("source_feed_id")!=feed: findings.append(F("PROFILE_FEED_MISMATCH",path,"Profile feed differs."))
    s=p.get("applicability_scope")
    if not isinstance(s,Mapping):
        findings.append(F("PROFILE_SCOPE_INVALID",path,"Profile applicability_scope is not an object.")); return
    feeds=s.get("source_feed_ids", [s.get("source_feed_id")] if s.get("source_feed_id") else None)
    if feeds is not None and feed not in feeds: findings.append(F("PROFILE_SCOPE_FEED_MISMATCH",path,"Feed outside profile scope."))
    if s.get("instrument_ids") is not None and instrument not in s["instrument_ids"]:
        findings.append(F("PROFILE_SCOPE_INSTRUMENT_MISMATCH",path,"Instrument outside profile scope."))
    if tf not in p.get("supported_timeframes",[]): findings.append(F("PROFILE_TIMEFRAME_UNSUPPORTED",path,"Timeframe not supported."))
    if s.get("timeframes") is not None and tf not in s["timeframes"]:
        findings.append(F("PROFILE_SCOPE_TIMEFRAME_MISMATCH",path,"Timeframe outside profile scope."))
def link_records(store,findings):
    for (typ,rid,_),items in store.items():
        if len(items)!=1: continue
        r=items[0]; p=f"{typ}:{rid}"
        if typ=="SOURCE_OBSERVATION":
            prof=profile_ref(r.get("source_capability_profile_ref"),store,findings,p+".source_capability_profile_ref")
            if prof:
                scope_equal(r,prof,("source_feed_id","source_adapter_id","source_adapter_version"),findings,p+"/PROFILE")
                profile_scope(prof,str(r.get("source_feed_id")),str(r.get("instrument_id")),str(r.get("timeframe")),findings,p+"/PROFILE")
        elif typ=="SOURCE_ADMISSION_ASSESSMENT":
            refs=r.get("observation_refs")
            if not isinstance(refs,list) or not refs:
                findings.append(F("OBSERVATION_REFERENCES_MISSING",p+".observation_refs","At least one observation reference is required.")); refs=[]
            for i,ref in enumerate(refs):
                o=resolve(ref,"SOURCE_OBSERVATION",store,findings,f"{p}.observation_refs[{i}]","record_id",typevalue="SOURCE_OBSERVATION")
                if o:
                    scope_equal(r,o,("source_feed_id","instrument_id","timeframe"),findings,f"{p}/OBS[{i}]")
                    if r.get("bar_key")!=o.get("bar_key"): findings.append(F("CROSS_RECORD_SCOPE_MISMATCH",f"{p}.observation_refs[{i}].bar_key","Bar keys differ."))
            receipt=resolve(r.get("receipt_evidence_ref"),"SOURCE_OBSERVATION",store,findings,p+".receipt_evidence_ref","record_id",typevalue="SOURCE_OBSERVATION")
            if receipt:
                scope_equal(r,receipt,("source_feed_id","instrument_id","timeframe"),findings,p+"/RECEIPT")
                if r.get("bar_key")!=receipt.get("bar_key"):
                    findings.append(F("CROSS_RECORD_SCOPE_MISMATCH",p+".receipt_evidence_ref.bar_key","Receipt evidence bar key differs."))
            prof=profile_ref(r.get("source_capability_profile_ref"),store,findings,p+".source_capability_profile_ref")
            if prof:
                scope_equal(r,prof,("source_feed_id",),findings,p+"/PROFILE")
                profile_scope(prof,str(r.get("source_feed_id")),str(r.get("instrument_id")),str(r.get("timeframe")),findings,p+"/PROFILE")
            registry_ref(r.get("calendar_artifact_ref"),"CALENDAR",store,findings,p+".calendar_artifact_ref")
            registry_ref(r.get("instrument_specification_artifact_ref"),"INSTRUMENT_SPECIFICATION",store,findings,p+".instrument_specification_artifact_ref")
            policy_ref(r.get("source_admission_policy_ref"),"SOURCE_ADMISSION",store,findings,p+".source_admission_policy_ref")
            if r.get("availability_assumption_policy_ref") is not None:
                policy_ref(r["availability_assumption_policy_ref"],"AVAILABILITY_ASSUMPTION",store,findings,p+".availability_assumption_policy_ref")
            sy=resolve(r.get("synchronization_assessment_ref"),"SOURCE_SYNCHRONIZATION_ASSESSMENT",store,findings,p+".synchronization_assessment_ref","record_id",typevalue="SOURCE_SYNCHRONIZATION_ASSESSMENT",hashed=False)
            if sy: scope_equal(r,sy,("source_feed_id","instrument_id","timeframe"),findings,p+"/SYNC")
            if r.get("source_revision_ref") is not None:
                resolve(r["source_revision_ref"],"SOURCE_CANDLE_REVISION",store,findings,p+".source_revision_ref","record_id",typevalue="SOURCE_CANDLE_REVISION",hashed=False)
        elif typ=="SOURCE_SYNCHRONIZATION_ASSESSMENT":
            prof=profile_ref(r.get("source_capability_profile_ref"),store,findings,p+".source_capability_profile_ref")
            if prof:
                scope_equal(r,prof,("source_feed_id","source_adapter_id","source_adapter_version"),findings,p+"/PROFILE")
                profile_scope(prof,str(r.get("source_feed_id")),str(r.get("instrument_id")),str(r.get("timeframe")),findings,p+"/PROFILE")
            registry_ref(r.get("calendar_artifact_ref"),"CALENDAR",store,findings,p+".calendar_artifact_ref")
            resolve(r.get("source_revision_snapshot_ref"),"SOURCE_REVISION_INDEX",store,findings,p+".source_revision_snapshot_ref","index_id","index_version",None)
        elif typ=="SOURCE_REVISION_INDEX":
            entries=r.get("entries")
            if not isinstance(entries,list):
                findings.append(F("REVISION_INDEX_ENTRIES_INVALID",p+".entries","entries must be an array.")); continue
            for i,e in enumerate(entries):
                if not isinstance(e,Mapping):
                    findings.append(F("REVISION_INDEX_ENTRY_INVALID",f"{p}.entries[{i}]","Entry must be an object.")); continue
                scope_equal(r,e,("source_feed_id",),findings,f"{p}.entries[{i}]")
                if e.get("selection_disposition")=="SELECTED":
                    resolve(e.get("source_admission_ref"),"SOURCE_ADMISSION_ASSESSMENT",store,findings,f"{p}.entries[{i}].source_admission_ref","record_id",typevalue="SOURCE_ADMISSION_ASSESSMENT")
        elif typ=="DATASET_MANIFEST":
            for field,family in (("calendar_artifact_refs","CALENDAR"),("instrument_specification_artifact_refs","INSTRUMENT_SPECIFICATION")):
                for i,x in enumerate(r.get(field,[]) if isinstance(r.get(field,[]),list) else []):
                    registry_ref(x,family,store,findings,f"{p}.{field}[{i}]")
            if r.get("source_revision_index_ref") is not None:
                resolve(r["source_revision_index_ref"],"SOURCE_REVISION_INDEX",store,findings,p+".source_revision_index_ref","index_id","index_version",None)
            if r.get("availability_basis_policy_ref") is not None:
                policy_ref(r["availability_basis_policy_ref"],"AVAILABILITY_ASSUMPTION",store,findings,p+".availability_basis_policy_ref")
        elif typ=="VALIDATION_CONTEXT":
            m=resolve(r.get("dataset_manifest_ref"),"DATASET_MANIFEST",store,findings,p+".dataset_manifest_ref","manifest_id","manifest_version",None)
            if m and r.get("dataset_lineage_id")!=m.get("dataset_lineage_id"):
                findings.append(F("CROSS_RECORD_LINEAGE_MISMATCH",p+".dataset_lineage_id","Context and manifest lineage differ."))
            if r.get("source_revision_index_ref") is not None:
                resolve(r["source_revision_index_ref"],"SOURCE_REVISION_INDEX",store,findings,p+".source_revision_index_ref","index_id","index_version",None)
            for field,fn in (("coverage_ledger_refs",lambda x,path:resolve(x,"COVERAGE_LEDGER",store,findings,path,"ledger_id","ledger_version",None)),
                             ("source_admission_evidence_refs",lambda x,path:resolve(x,"SOURCE_ADMISSION_ASSESSMENT",store,findings,path,"record_id",typevalue="SOURCE_ADMISSION_ASSESSMENT")),
                             ("source_synchronization_evidence_refs",lambda x,path:resolve(x,"SOURCE_SYNCHRONIZATION_ASSESSMENT",store,findings,path,"record_id",typevalue="SOURCE_SYNCHRONIZATION_ASSESSMENT"))):
                for i,x in enumerate(r.get(field,[]) if isinstance(r.get(field,[]),list) else []): fn(x,f"{p}.{field}[{i}]")
            for i,x in enumerate(r.get("resolved_registry_artifact_refs",[]) if isinstance(r.get("resolved_registry_artifact_refs",[]),list) else []):
                if isinstance(x,Mapping): registry_ref(x,str(x.get("artifact_type")),store,findings,f"{p}.resolved_registry_artifact_refs[{i}]")
            for i,x in enumerate(r.get("resolved_policy_refs",[]) if isinstance(r.get("resolved_policy_refs",[]),list) else []):
                if isinstance(x,Mapping): policy_ref(x,str(x.get("policy_family")),store,findings,f"{p}.resolved_policy_refs[{i}]")

def validate_evidence_bundle(records:Sequence[Mapping[str,Any]],raw_payloads:Mapping[str,bytes])->IntegrityReport:
    """Verify exact raw payload bytes, content hashes, typed refs, and scope coherence."""
    findings=[]; store={}; vr=vp=0
    if not isinstance(records,Sequence) or isinstance(records,(str,bytes,bytearray)):
        return IntegrityReport("BLOCKED",0,0,(F("BUNDLE_RECORDS_INVALID","records","records must be a sequence."),))
    if not isinstance(raw_payloads,Mapping):
        return IntegrityReport("BLOCKED",0,0,(F("RAW_PAYLOAD_MAP_INVALID","raw_payloads","Expected a mapping of payload refs to bytes."),))
    for i,env in enumerate(records):
        path=f"records[{i}]"
        if not isinstance(env,Mapping) or not isinstance(env.get("record_type"),str) or not isinstance(env.get("record"),Mapping):
            findings.append(F("BUNDLE_RECORD_INVALID",path,"Expected typed record envelope.")); continue
        typ=env["record_type"]; rec=env["record"]
        if typ not in IDS:
            findings.append(F("BUNDLE_RECORD_TYPE_UNSUPPORTED",path,f"Unsupported record type {typ!r}.")); continue
        try: key=identity(typ,rec)
        except Exception:
            findings.append(F("BUNDLE_RECORD_ID_INVALID",path,"Identity fields are missing.")); continue
        store.setdefault(key,[]).append(rec)
        if typ in RECIPES:
            try: ok,stored,expected=verify_record_content_hash(typ,dict(rec))
            except EvidenceHashError as exc:
                findings.append(F("RECORD_HASH_INVALID",path,str(exc))); continue
            if not ok:
                findings.append(F("RECORD_HASH_MISMATCH",path,f"Stored {stored}; recomputed {expected}.")); continue
        vr+=1
    for k,v in store.items():
        if len(v)>1: findings.append(F("BUNDLE_RECORD_DUPLICATE",f"{k[0]}:{k[1]}",f"{len(v)} records share typed identity."))
    for (typ,rid,_),items in store.items():
        if typ!="SOURCE_OBSERVATION" or len(items)!=1: continue
        rec=items[0]; ref=rec.get("raw_payload_ref"); declared=rec.get("raw_payload_hash"); path=f"SOURCE_OBSERVATION:{rid}.raw_payload_ref"
        if not isinstance(ref,str) or not ref:
            findings.append(F("RAW_PAYLOAD_REFERENCE_INVALID",path,"raw_payload_ref missing.")); continue
        payload=raw_payloads.get(ref)
        if payload is None: findings.append(F("RAW_PAYLOAD_MISSING",path,"Exact raw bytes absent.")); continue
        if not isinstance(payload,bytes): findings.append(F("RAW_PAYLOAD_TYPE_INVALID",path,"Payload must be bytes.")); continue
        actual=hashlib.sha256(payload).hexdigest()
        if not isinstance(declared,str) or not HEX.fullmatch(declared):
            findings.append(F("RAW_PAYLOAD_HASH_INVALID",path,"raw_payload_hash must be lowercase SHA-256."))
        elif declared!=actual: findings.append(F("RAW_PAYLOAD_HASH_MISMATCH",path,f"Declared {declared}; actual {actual}."))
        else: vp+=1
    link_records(store,findings)
    ordered=tuple(sorted(set(findings)))
    return IntegrityReport("BLOCKED" if ordered else "INTEGRITY_VERIFIED",vr,vp,ordered)
