# app.py
import json
import os
import re
import datetime as dt
from typing import Dict, List, Any, Tuple

import pandas as pd
import streamlit as st

APP_TITLE = "QA Checklist"
STATE_FILE = "checklist_state.json"


# -----------------------------
# Helpers
# -----------------------------
def slugify(s: str) -> str:
    s = s.strip().lower()
    s = re.sub(r"[^a-z0-9]+", "_", s)
    s = re.sub(r"_+", "_", s).strip("_")
    return s or "item"


def now_iso() -> str:
    return dt.datetime.now().isoformat(timespec="seconds")


def load_state() -> Dict[str, Any]:
    if os.path.exists(STATE_FILE):
        try:
            with open(STATE_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return {}
    return {}


def save_state(state: Dict[str, Any]) -> None:
    tmp = STATE_FILE + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(state, f, indent=2, ensure_ascii=False)
    os.replace(tmp, STATE_FILE)


def ensure_item_state(state: Dict[str, Any], item_id: str) -> None:
    items = state.setdefault("items", {})
    if item_id not in items:
        items[item_id] = {
            "checked": False,
            "notes": "",
            "updated_at": None,
        }


def set_checked(state: Dict[str, Any], item_id: str, checked: bool) -> None:
    ensure_item_state(state, item_id)
    state["items"][item_id]["checked"] = bool(checked)
    state["items"][item_id]["updated_at"] = now_iso()


def set_notes(state: Dict[str, Any], item_id: str, notes: str) -> None:
    ensure_item_state(state, item_id)
    state["items"][item_id]["notes"] = notes
    state["items"][item_id]["updated_at"] = now_iso()


def compute_progress(state: Dict[str, Any], item_ids: List[str]) -> Tuple[int, int, float]:
    total = len(item_ids)
    if total == 0:
        return 0, 0, 0.0
    done = 0
    for iid in item_ids:
        ensure_item_state(state, iid)
        if state["items"][iid]["checked"]:
            done += 1
    return done, total, done / total


# -----------------------------
# Checklist definition (from your paste)
# -----------------------------
# Structure: section -> list of groups (optional) -> items
CHECKLIST: List[Dict[str, Any]] = [
    {
        "section": "Logging into Web App",
        "groups": [
            {
                "group": None,
                "items": [
                    "Wrong Information blocked",
                    "Correct information approved",
                    "Previous Username Saved",
                    "User Receives no unnecessary popups/errors on login",
                ],
            }
        ],
    },
    {
        "section": "Data Acq",
        "groups": [
            {
                "group": "Launch",
                "items": [
                    "Launch from exe file",
                ],
            },
            {
                "group": "Setup",
                "items": [
                    "Previous setup saved",
                ],
            },
            {
                "group": "Log In",
                "items": [
                    "Wrong information blocked",
                    "Correct information approved",
                    "Previous Username saved",
                ],
            },
            {
                "group": "Project well selection",
                "items": [
                    "Ensure you can only see jobs assigned to you",
                ],
            },
            {
                "group": "Streaming",
                "items": [
                    "CSV: Continues to stream to CSV on desktop if internet connection is interrupted.",
                    "Project File - Stream to correct well.",
                    "Correct time using PC time and date",
                    "Correct time not using PC time and date",
                    "Append",
                    "Overwrite",
                ],
            },
            {
                "group": "Launch DA from web app",
                "items": [
                    "Setup",
                    "Log In",
                    "Streaming",
                    "CSV: Continues to stream to CSV on desktop if internet connection is interrupted.",
                    "Project File - Stream to correct well.",
                ],
            },
        ],
    },
    {
        "section": "Home",
        "groups": [
            {
                "group": None,
                "items": [
                    "Import new project",
                    "Project ID imports",
                    "Salesforce data and all wells pull in correctly.",
                    "Create",
                    "Edit project",
                    "Add new items to drop downs",
                    "Search bars",
                ],
            }
        ],
    },
    {
        "section": "Frac Ops",
        "groups": [
            {
                "group": "Plots",
                "items": [
                    "Layout",
                    "Main Plot",
                    "Shows streaming data without requiring refresh",
                    "Show/Hide functionality",
                    "ISIP",
                    "Stg",
                    "Dsgn Chng",
                    "Dh Trnst",
                    "Box Mpty",
                    "Slope",
                    "Rng",
                    "Pressure test",
                    "Ball Drop",
                    "Step Down Test",
                    "Diverter",
                ],
            },
            {
                "group": "Parameters",
                "items": [
                    "Chemical Plot",
                    "Dsgn Chng",
                    "Parameters",
                ],
            },
            {
                "group": "Additional plots",
                "items": [
                    "Calculated channels working",
                    "BHTP",
                    "Hydrostatic pressure",
                    "Bottom Hole Prop Conc",
                    "Pump down info",
                    "Stage inputs",
                    "Pump Schedule",
                    "Digital Counters",
                    "Stage Tracker",
                    "Sand Tracking Widget (Needs to be added.)",
                ],
            },
        ],
    },
    {
        "section": "Params Setup",
        "groups": [
            {
                "group": None,
                "items": [
                    "Configure Parameters",
                    "Save Parameters to Profile",
                    "Save Parameters to Stage",
                    "Modify Existing Parameters",
                    "New Preset",
                    "Formulas",
                    "Opening a Preset Parameter Template",
                    "Calculated Channel Status",
                    "Fix dropdown selection in pop up to choose wells/stages quickly.",
                ],
            }
        ],
    },
    {
        "section": "Upload Data Via .csv",
        "groups": [
            {
                "group": None,
                "items": [
                    "Time Zone correct",
                    "Data uploads files",
                    "Show CSV Status",
                ],
            }
        ],
    },
    {
        "section": "Data Van View",
        "groups": [
            {
                "group": "Plots",
                "items": [
                    "Digital Counters",
                    "Live Wellbore",
                    "Current Ops",
                    "Log Log Chart",
                ],
            }
        ],
    },
    {
        "section": "Layout",
        "groups": [
            {
                "group": None,
                "items": [
                    "Save",
                    "Recall",
                ],
            }
        ],
    },
    {
        "section": "Project setup",
        "groups": [
            {
                "group": "Project",
                "items": [
                    "Operator Information",
                    "Location",
                    "Grace Periods and Acceptable Variance",
                ],
            },
            {
                "group": "Well Info",
                "items": [
                    "Well Setup",
                    "Add Fluids",
                    "Add Proppant",
                    "Change Commercial Name",
                    "Add chemicals",
                    "Change units",
                    "Change Commercial Name",
                ],
            },
            {
                "group": "Wellbore",
                "items": [
                    "Directional Survey",
                    "Casing",
                    "Perforation Information",
                ],
            },
            {
                "group": "Pump Design",
                "items": [
                    "+ Pump Schedule",
                    "Duplicate Configuration",
                    "Assign stages",
                    "Change stages assigned",
                    "Remove Pump schedule",
                    "Load Pump Schedule",
                ],
            },
            {
                "group": "Cost Sheet",
                "items": [
                    "Quote",
                    "Tickets",
                    "Test Different formulas",
                    "Iteration Management",
                    "Expendables",
                    "Quote Analysis",
                    "Well Inputs",
                    "Stage Data",
                    "Transfer Data",
                ],
            },
            {
                "group": "Dashboards PJR",
                "items": [
                    "Time Tracker",
                    "Time Log",
                    "Daily Frac Summary",
                    "Equipment Issues",
                    "Vendor Information",
                    "Info",
                    "Distribution List",
                    "Scorecard",
                ],
            },
        ],
    },
    {
        "section": "Sand Tracking",
        "groups": [
            {
                "group": "Different sand systems",
                "items": [
                    "Different sand systems Boxes/Silos/Other",
                ],
            },
            {
                "group": "Sand Box BOL",
                "items": [
                    "Allowed/Denied list correct",
                    "API Box Call",
                    "ctrl+shift+S",
                    "API button",
                    "Manual entry",
                ],
            },
            {
                "group": "Box Tracker",
                "items": [
                    "Create run list",
                    "Empty boxes",
                    "Capture sand",
                    "Save button",
                    "Sand Info",
                    "Sand Summary",
                ],
            },
            {
                "group": "Silo BOL / Silo Tracker",
                "items": [
                    "Silo BOL",
                    "Silo Tracker",
                    "Create run list",
                    "Empty boxes",
                    "Capture sand",
                ],
            },
        ],
    },
    {
        "section": "Chemicals",
        "groups": [
            {
                "group": None,
                "items": [
                    "Chemical Summary",
                    "Chemical Dispatch",
                    "Chemical Map",
                ],
            }
        ],
    },
    {
        "section": "QAQC",
        "groups": [
            {
                "group": None,
                "items": [
                    "Bucket Testing (Needs to be expanded, multiple pump types (6/18’s), multiple blenders, no Dry Adds currently, no ability to change test volumes)",
                    "Sieve Analysis (No proppant type present, unable to test)",
                    "Inversion Testing (Needs to be added)",
                    "Water Analysis (Needs to be added)",
                    "Moisture Test (Needs to be added)",
                ],
            }
        ],
    },
    {
        "section": "Email",
        "groups": [
            {
                "group": None,
                "items": [
                    "Stage Summary",
                    "Design Plot",
                    "Chemical Plot",
                    "Design Summary",
                ],
            }
        ],
    },
    {
        "section": "Export",
        "groups": [
            {
                "group": None,
                "items": [
                    "Export",
                ],
            }
        ],
    },
    {
        "section": "Calculators",
        "groups": [
            {
                "group": None,
                "items": [
                    "Formula References (Needs minor fixes and maybe additional formulas added)",
                    "Acidtest tube (Needs further testing.)",
                    "Split Flowtest tube (Needs further testing.)",
                    "Rate/Conctest tube (Needs further testing.)",
                    "Auger Speed test tube (Needs further testing.)",
                    "Casing (Option available, calculator not actually present)",
                ],
            }
        ],
    },
]


def flatten_checklist() -> List[Dict[str, str]]:
    """Flatten to rows: section, group, text, id"""
    rows: List[Dict[str, str]] = []
    seen = set()
    for s in CHECKLIST:
        section = s["section"]
        for g in s["groups"]:
            group = g.get("group")
            for text in g["items"]:
                base = f"{section}|{group or ''}|{text}"
                iid = slugify(base)
                # Ensure uniqueness even if duplicates exist
                if iid in seen:
                    # add a short suffix
                    suffix = 2
                    while f"{iid}_{suffix}" in seen:
                        suffix += 1
                    iid = f"{iid}_{suffix}"
                seen.add(iid)
                rows.append(
                    {
                        "id": iid,
                        "section": section,
                        "group": group or "",
                        "text": text,
                    }
                )
    return rows


ROWS = flatten_checklist()


# -----------------------------
# Streamlit UI
# -----------------------------
st.set_page_config(page_title=APP_TITLE, layout="wide")
st.title(APP_TITLE)

state = load_state()
state.setdefault("meta", {})
state.setdefault("items", {})

with st.sidebar:
    st.header("Session")
    state["meta"]["project_name"] = st.text_input(
        "Project / Job Name (optional)",
        value=state["meta"].get("project_name", ""),
    )
    state["meta"]["owner"] = st.text_input(
        "Tester / Owner (optional)",
        value=state["meta"].get("owner", ""),
    )

    st.divider()

    q = st.text_input("Search", value=state["meta"].get("search", ""))
    state["meta"]["search"] = q

    only_open = st.checkbox("Show only incomplete", value=bool(state["meta"].get("only_open", False)))
    state["meta"]["only_open"] = only_open

    st.divider()

    all_ids = [r["id"] for r in ROWS]
    done, total, pct = compute_progress(state, all_ids)
    st.metric("Overall progress", f"{done}/{total}", f"{pct:.0%}")
    st.progress(pct)

    st.divider()

    col_a, col_b = st.columns(2)
    with col_a:
        if st.button("Export JSON", use_container_width=True):
            export = {
                "meta": state.get("meta", {}),
                "exported_at": now_iso(),
                "rows": [
                    {
                        **r,
                        "checked": bool(state["items"].get(r["id"], {}).get("checked", False)),
                        "notes": state["items"].get(r["id"], {}).get("notes", ""),
                        "updated_at": state["items"].get(r["id"], {}).get("updated_at", None),
                    }
                    for r in ROWS
                ],
            }
            st.download_button(
                "Download",
                data=json.dumps(export, indent=2, ensure_ascii=False),
                file_name="checklist_export.json",
                mime="application/json",
                use_container_width=True,
            )

    with col_b:
        if st.button("Export CSV", use_container_width=True):
            df = pd.DataFrame(
                [
                    {
                        "section": r["section"],
                        "group": r["group"],
                        "item": r["text"],
                        "checked": bool(state["items"].get(r["id"], {}).get("checked", False)),
                        "notes": state["items"].get(r["id"], {}).get("notes", ""),
                        "updated_at": state["items"].get(r["id"], {}).get("updated_at", None),
                        "id": r["id"],
                    }
                    for r in ROWS
                ]
            )
            st.download_button(
                "Download",
                data=df.to_csv(index=False),
                file_name="checklist_export.csv",
                mime="text/csv",
                use_container_width=True,
            )

    st.divider()

    if st.button("Reset ALL (clear checks + notes)", type="primary", use_container_width=True):
        state["items"] = {}
        state["meta"]["last_reset_at"] = now_iso()
        save_state(state)
        st.rerun()

# Persist meta changes
save_state(state)

# Group rows by section/group
sections: Dict[str, Dict[str, List[Dict[str, str]]]] = {}
for r in ROWS:
    sections.setdefault(r["section"], {}).setdefault(r["group"], []).append(r)

# Filter logic
def row_matches(r: Dict[str, str]) -> bool:
    if q:
        hay = f"{r['section']} {r['group']} {r['text']}".lower()
        if q.lower() not in hay:
            return False
    if only_open:
        ensure_item_state(state, r["id"])
        if state["items"][r["id"]]["checked"]:
            return False
    return True

# Render sections
for section_name, groups in sections.items():
    # Build list of IDs in section for progress + bulk actions
    section_rows = [r for g_rows in groups.values() for r in g_rows]
    section_rows = [r for r in section_rows if row_matches(r)]
    if not section_rows:
        continue

    section_ids = [r["id"] for r in section_rows]
    s_done, s_total, s_pct = compute_progress(state, section_ids)

    with st.container():
        st.subheader(f"{section_name}")
        st.caption(f"Progress: {s_done}/{s_total} ({s_pct:.0%})")

        c1, c2, c3 = st.columns([1, 1, 6])
        with c1:
            if st.button(f"Complete section", key=f"complete_{slugify(section_name)}"):
                for iid in section_ids:
                    set_checked(state, iid, True)
                save_state(state)
                st.rerun()
        with c2:
            if st.button(f"Clear section", key=f"clear_{slugify(section_name)}"):
                for iid in section_ids:
                    set_checked(state, iid, False)
                    set_notes(state, iid, "")
                save_state(state)
                st.rerun()

        # Render groups within section
        for group_name, group_rows in groups.items():
            visible_rows = [r for r in group_rows if row_matches(r)]
            if not visible_rows:
                continue

            title = group_name if group_name else "General"
            with st.expander(title, expanded=(group_name == "")):
                for r in visible_rows:
                    iid = r["id"]
                    ensure_item_state(state, iid)

                    left, right = st.columns([2, 1])
                    with left:
                        checked = st.checkbox(
                            r["text"],
                            value=bool(state["items"][iid]["checked"]),
                            key=f"chk_{iid}",
                        )
                        if checked != bool(state["items"][iid]["checked"]):
                            set_checked(state, iid, checked)
                            save_state(state)

                    with right:
                        notes = st.text_input(
                            "Notes",
                            value=state["items"][iid].get("notes", ""),
                            key=f"notes_{iid}",
                            label_visibility="collapsed",
                            placeholder="Notes / defects / ticket #",
                        )
                        if notes != state["items"][iid].get("notes", ""):
                            set_notes(state, iid, notes)
                            save_state(state)

st.divider()
st.caption(
    f"State file: {STATE_FILE} • Last saved: {now_iso()} • "
    f"Project: {state['meta'].get('project_name','') or '—'}"
)
