"""Streamlit: four-slot progression + verification + confirm (CXL / G-BA)."""

from __future__ import annotations

import tempfile
from pathlib import Path
from typing import Optional

import streamlit as st

from kera_progress.models import ConfirmEyePair, ConfirmRequest, VisitValues
from kera_progress.progression import analyze_four_slots, confirm_analysis
from kera_progress.storage import save_confirm_request
from kera_progress.validation import FourSlotPaths


def _tmp_from_upload(upload) -> Optional[Path]:
    if upload is None:
        return None
    data = upload.getvalue()
    if not data:
        return None
    suf = Path(upload.name).suffix.lower() or ".pdf"
    fd, name = tempfile.mkstemp(suffix=suf)
    import os

    os.close(fd)
    p = Path(name)
    p.write_bytes(data)
    return p


def _fmt_num(v: Optional[float]) -> str:
    if v is None:
        return ""
    return str(v).replace(".", ",")


def _parse_state(key: str) -> Optional[float]:
    raw = (st.session_state.get(key) or "").strip().replace(",", ".")
    if not raw:
        return None
    try:
        return float(raw)
    except ValueError:
        return None


def main() -> None:
    st.set_page_config(page_title="KeraProgress — Pentacam Progression", layout="wide")
    st.title("Pentacam — Progression & G-BA (CXL)")
    st.caption(
        "Vier PDFs (OD/OS × Baseline/Follow-up). Pro Auge: beide Zeitpunkte oder keines."
    )

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        od_bl = st.file_uploader("OD Baseline", type=["pdf"], key="fu_od_bl")
    with c2:
        od_fu = st.file_uploader("OD Follow-up", type=["pdf"], key="fu_od_fu")
    with c3:
        os_bl = st.file_uploader("OS Baseline", type=["pdf"], key="fu_os_bl")
    with c4:
        os_fu = st.file_uploader("OS Follow-up", type=["pdf"], key="fu_os_fu")

    force_ocr = st.checkbox("OCR erzwingen (gescannte PDFs)", value=False)
    show_text = st.checkbox("Erkannten Text (Snippet) anzeigen", value=False)

    if st.button("Analysieren (Extraktion)", type="primary"):
        paths_tmp: list[Path] = []
        try:
            p_od_bl = _tmp_from_upload(od_bl)
            p_od_fu = _tmp_from_upload(od_fu)
            p_os_bl = _tmp_from_upload(os_bl)
            p_os_fu = _tmp_from_upload(os_fu)
            for p in (p_od_bl, p_od_fu, p_os_bl, p_os_fu):
                if p:
                    paths_tmp.append(p)
            fp = FourSlotPaths(p_od_bl, p_od_fu, p_os_bl, p_os_fu)
            res = analyze_four_slots(
                fp,
                force_ocr=force_ocr,
                include_text_sample=show_text,
            )
            st.session_state["analysis"] = res.model_dump()
            st.session_state.pop("confirm", None)
            for eye in ("od", "os"):
                pair = res.eyes.get(eye)
                if not pair:
                    continue
                for visit in ("baseline", "followup"):
                    pl = getattr(pair, visit, None)
                    if pl is None:
                        continue
                    st.session_state[f"{eye}_{visit}_kmax"] = _fmt_num(pl.kmax_front_d)
                    st.session_state[f"{eye}_{visit}_asti"] = _fmt_num(pl.asti_dpt)
                    st.session_state[f"{eye}_{visit}_pachy"] = _fmt_num(pl.pachy_um)
        finally:
            for p in paths_tmp:
                p.unlink(missing_ok=True)

    if "analysis" not in st.session_state:
        return

    data = st.session_state["analysis"]
    for e in data.get("errors", []):
        st.error(e)
    for w in data.get("warnings", []):
        st.warning(w)

    st.subheader("Datenprüfung — Werte korrigieren, dann „Werte bestätigen“")
    st.text_input("Baseline-Datum (ISO, optional)", key="iso_bl")
    st.text_input("Follow-up-Datum (ISO, optional)", key="iso_fu")
    st.text_input("Patienten-ID (optional)", key="pid")
    persist = st.checkbox("Nach Bestätigung in SQLite speichern (~/.kera_progress/)", value=False)

    for eye in ("od", "os"):
        pair = data.get("eyes", {}).get(eye) or {}
        if not pair.get("baseline") and not pair.get("followup"):
            continue
        st.markdown(f"### {eye.upper()}")
        bc, fc = st.columns(2)
        for visit, col in (("baseline", bc), ("followup", fc)):
            pl = pair.get(visit)
            with col:
                st.markdown(f"**{visit}**")
                if not pl:
                    st.info("—")
                    continue
                st.text_input(
                    "Kmax anterior (D)",
                    key=f"{eye}_{visit}_kmax",
                )
                st.text_input(
                    "Asti (D)",
                    key=f"{eye}_{visit}_asti",
                )
                st.text_input(
                    "Dünnste Stelle (µm)",
                    key=f"{eye}_{visit}_pachy",
                )
                for n in pl.get("notes") or []:
                    st.caption(n)
                if show_text and pl.get("text_sample"):
                    with st.expander("Rohtext"):
                        st.text(str(pl["text_sample"])[:4000])

    if st.button("Werte bestätigen — Δ & G-BA"):
        od_pair: Optional[ConfirmEyePair] = None
        os_pair: Optional[ConfirmEyePair] = None
        for eye in ("od", "os"):
            pair = data.get("eyes", {}).get(eye) or {}
            if not pair.get("baseline") and not pair.get("followup"):
                continue
            bl = VisitValues(
                kmax_front_d=_parse_state(f"{eye}_baseline_kmax"),
                asti_dpt=_parse_state(f"{eye}_baseline_asti"),
                pachy_um=_parse_state(f"{eye}_baseline_pachy"),
            )
            fu = VisitValues(
                kmax_front_d=_parse_state(f"{eye}_followup_kmax"),
                asti_dpt=_parse_state(f"{eye}_followup_asti"),
                pachy_um=_parse_state(f"{eye}_followup_pachy"),
            )
            cp = ConfirmEyePair(baseline=bl, followup=fu)
            if eye == "od":
                od_pair = cp
            else:
                os_pair = cp

        req = ConfirmRequest(
            patient_id=(st.session_state.get("pid") or "").strip() or None,
            baseline_date_iso=(st.session_state.get("iso_bl") or "").strip() or None,
            followup_date_iso=(st.session_state.get("iso_fu") or "").strip() or None,
            od=od_pair,
            os=os_pair,
        )

        conf = confirm_analysis(req)
        st.session_state["confirm"] = conf.model_dump()
        if persist:
            try:
                ids = save_confirm_request(req)
                st.success(f"SQLite: gespeichert (IDs {ids})")
            except Exception as e:
                st.warning(f"SQLite: {e}")

    if "confirm" in st.session_state:
        st.divider()
        st.subheader("Δ & G-BA")
        cd = st.session_state["confirm"]
        for eye, block in cd.get("eyes", {}).items():
            st.markdown(f"#### {eye.upper()}")
            d = block.get("deltas") or {}
            st.write(
                f"ΔKmax: {d.get('dkmax_d')} D | ΔAsti: {d.get('dasti_dpt')} D | "
                f"ΔPachy: {d.get('dpachy_um')} µm ({d.get('dpachy_pct')} %)"
            )
            gb = block.get("g_ba") or {}
            if gb.get("eligible"):
                st.success("**Eligible (G-BA-Schwellen)** — klinisch verifizieren.")
            else:
                st.info("Nicht eligible oder Zeitfenster / Daten unvollständig.")
            for line in gb.get("human_readable", []):
                st.write(line)


if __name__ == "__main__":
    main()
