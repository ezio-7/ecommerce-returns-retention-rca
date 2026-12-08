"""Build draw.io process flows (AS-IS / TO-BE), Jira import CSV + markdown stories."""
import csv
from xml.sax.saxutils import escape
from content import ROOT, STORIES

LANE_H, COL_W, X0, LABEL_W = 120, 190, 0, 130


def diagram(name, lanes, nodes, edges, legend):
    """nodes: id -> (lane_idx, col, text, kind) kind in task|pain|decision|start|end|improve"""
    cells = ['<mxCell id="0"/>', '<mxCell id="1" parent="0"/>']
    ncols = max(n[1] for n in nodes.values()) + 1
    width = LABEL_W + ncols * COL_W + 20
    cells.append(f'<mxCell id="title" value="{escape(name)}" style="text;html=1;fontSize=20;fontStyle=1;fontColor=#1F3864;align=left;" vertex="1" parent="1">'
                 f'<mxGeometry x="0" y="-60" width="{width}" height="30" as="geometry"/></mxCell>')
    for i, lane in enumerate(lanes):
        fill = "#F5F8FC" if i % 2 == 0 else "#FFFFFF"
        cells.append(f'<mxCell id="lane{i}" value="{escape(lane)}" style="swimlane;horizontal=0;startSize={LABEL_W - 100};html=1;fontStyle=1;fillColor=#DDEBF7;swimlaneFillColor={fill};strokeColor=#9DB3D3;fontColor=#1F3864;" vertex="1" parent="1">'
                     f'<mxGeometry x="{X0}" y="{i * LANE_H}" width="{width}" height="{LANE_H}" as="geometry"/></mxCell>')
    styles = {
        "task": "rounded=1;whiteSpace=wrap;html=1;fillColor=#FFFFFF;strokeColor=#1F3864;fontSize=11;",
        "pain": "rounded=1;whiteSpace=wrap;html=1;fillColor=#FDE2E1;strokeColor=#C00000;fontSize=11;",
        "improve": "rounded=1;whiteSpace=wrap;html=1;fillColor=#E2F0D9;strokeColor=#2E7D32;fontSize=11;fontStyle=1;",
        "decision": "rhombus;whiteSpace=wrap;html=1;fillColor=#FFF2CC;strokeColor=#BF9000;fontSize=10;",
        "start": "ellipse;whiteSpace=wrap;html=1;fillColor=#1F3864;fontColor=#FFFFFF;strokeColor=none;fontSize=11;",
        "end": "ellipse;whiteSpace=wrap;html=1;fillColor=#595959;fontColor=#FFFFFF;strokeColor=none;fontSize=11;",
    }
    for nid, (lane, col, text, kind) in nodes.items():
        w, h = (130, 80) if kind == "decision" else (150, 62) if kind not in ("start", "end") else (110, 50)
        x = LABEL_W - 100 + 30 + col * COL_W + (150 - w) / 2
        y = (LANE_H - h) / 2
        cells.append(f'<mxCell id="{nid}" value="{escape(text).replace(chr(10), "&lt;br&gt;")}" style="{styles[kind]}" vertex="1" parent="lane{lane}">'
                     f'<mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/></mxCell>')
    for k, (a, b, label) in enumerate(edges):
        cells.append(f'<mxCell id="e{k}" value="{escape(label)}" style="edgeStyle=orthogonalEdgeStyle;rounded=1;html=1;endArrow=block;strokeColor=#404040;fontSize=10;" edge="1" parent="1" source="{a}" target="{b}">'
                     f'<mxGeometry relative="1" as="geometry"/></mxCell>')
    y = len(lanes) * LANE_H + 20
    for k, (kind, text) in enumerate(legend):
        cells.append(f'<mxCell id="lg{k}" value="{escape(text)}" style="{styles[kind]}" vertex="1" parent="1">'
                     f'<mxGeometry x="{k * 260}" y="{y}" width="240" height="40" as="geometry"/></mxCell>')
    return f'<diagram name="{escape(name)}"><mxGraphModel dx="1400" dy="900" grid="1" gridSize="10" guides="1" page="0"><root>{"".join(cells)}</root></mxGraphModel></diagram>'


LANES = ["Customer", "Website / App", "Customer Support", "Courier", "Warehouse & QC", "Finance", "Category / Ops teams"]

as_is_nodes = {
    "s": (0, 0, "Receives order\n(often late with SwiftShip)", "start"),
    "a1": (0, 1, "Unhappy with fit / damage / looks", "task"),
    "a2": (1, 2, "Raises return - free-text reason, no photo", "pain"),
    "a3": (2, 3, "Manually reviews & re-keys reason (1-2 days)", "pain"),
    "d1": (2, 4, "Eligible?", "decision"),
    "rej": (0, 5, "Return rejected -> complaint", "end"),
    "a4": (3, 5, "Pickup in 3-5 days", "pain"),
    "a5": (4, 6, "Receives item, QC check", "task"),
    "a6": (5, 7, "Refund in 7-10 days", "pain"),
    "a7": (6, 8, "Monthly Excel report, total return rate only", "pain"),
    "e": (0, 8, "No follow-up -> customer does not buy again", "end"),
}
as_is_edges = [("s", "a1", ""), ("a1", "a2", ""), ("a2", "a3", ""), ("a3", "d1", ""), ("d1", "rej", "No"), ("d1", "a4", "Yes"),
               ("a4", "a5", ""), ("a5", "a6", ""), ("a6", "a7", ""), ("a6", "e", "")]

to_be_nodes = {
    "p0": (1, 0, "PDP shows brand size chart + 'fits small' badge; fit finder", "improve"),
    "s": (0, 0, "Places order", "start"),
    "c0": (3, 1, "Courier chosen by SLA scorecard; fragile packaging", "improve"),
    "a1": (0, 2, "Wants to return", "task"),
    "a2": (1, 3, "Structured reason code + size sub-reason; photo for damage", "improve"),
    "d1": (1, 4, "Size/Fit issue?", "decision"),
    "ex": (1, 5, "Offer instant exchange for correct size", "improve"),
    "a3": (2, 5, "Auto-approve low-risk returns; CS handles exceptions only", "improve"),
    "a4": (3, 6, "Pickup within 48 h", "task"),
    "a5": (4, 7, "QC verifies reason code; feeds defect log", "task"),
    "a6": (5, 7, "Refund on pickup for trusted customers", "improve"),
    "a7": (6, 8, "Daily Power BI: brand / courier / reason; alert at > 30%", "improve"),
    "a8": (6, 9, "Weekly RCA review: fix size charts, listings, courier mix", "improve"),
    "a9": (2, 9, "Service-recovery journey within 48 h of a bad first order", "improve"),
    "e": (0, 10, "Customer retained", "end"),
}
to_be_edges = [("s", "p0", ""), ("s", "c0", ""), ("c0", "a1", ""), ("a1", "a2", ""), ("a2", "d1", ""), ("d1", "ex", "Yes"), ("d1", "a3", "No"),
               ("ex", "a4", ""), ("a3", "a4", ""), ("a4", "a5", ""), ("a5", "a6", ""), ("a5", "a7", ""), ("a7", "a8", ""), ("a8", "a9", ""), ("a9", "e", "")]

xml = ('<mxfile host="app.diagrams.net" type="device">'
       + diagram("AS-IS: Returns process (pain points in red)", LANES, as_is_nodes, as_is_edges,
                 [("pain", "Pain point / root-cause contributor"), ("task", "Process step"), ("decision", "Decision")])
       + diagram("TO-BE: Returns & retention process (improvements in green)", LANES, to_be_nodes, to_be_edges,
                 [("improve", "New / improved step"), ("task", "Unchanged step"), ("decision", "Decision")])
       + "</mxfile>")
(ROOT / "03_Process_Flows" / "returns_process.drawio").write_text(xml)
print("drawio saved")

# ---------------- Jira ----------------
with open(ROOT / "07_Jira" / "jira_import_user_stories.csv", "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["Issue Type", "Summary", "Description", "Acceptance Criteria", "Epic Name", "Priority", "Story Points", "Sprint", "Labels"])
    for epic in dict.fromkeys(s[1] for s in STORIES):
        w.writerow(["Epic", epic, f"Epic: {epic}", "", epic, "High", "", "", "returns-rca"])
    for sid, epic, persona, want, so, ac, prio, pts, sprint in STORIES:
        w.writerow(["Story", f"[{sid}] {want[0].upper() + want[1:60]}...", f"As a {persona}, I want {want}, so that {so}.",
                    "\n".join(f"AC{k}: {a}" for k, a in enumerate(ac, 1)), epic, prio, pts, sprint, "returns-rca"])

md = ["# User Stories & Acceptance Criteria - Returns & Retention Analytics (Jira project RRA)\n",
      "Import `jira_import_user_stories.csv` via Jira > Settings > System > External System Import > CSV (map columns 1:1). "
      "Screenshot the board/backlog after import for your portfolio.\n",
      "| Epic | Stories | Points |", "|---|---|---|"]
for epic in dict.fromkeys(s[1] for s in STORIES):
    ss = [s for s in STORIES if s[1] == epic]
    md.append(f"| {epic} | {', '.join(s[0] for s in ss)} | {sum(s[7] for s in ss)} |")
md.append(f"| **Total** | {len(STORIES)} stories | **{sum(s[7] for s in STORIES)}** |\n")
md.append("Definition of Ready: story has persona, value statement, Given/When/Then criteria, data source identified, estimated.  \n"
          "Definition of Done: built, peer-reviewed, numbers reconciled to SQL, UAT case passed, documented in FRD.\n")
for sid, epic, persona, want, so, ac, prio, pts, sprint in STORIES:
    md.append(f"## {sid} - {want[0].upper() + want[1:70]}...\n")
    md.append(f"**Epic:** {epic} | **Priority:** {prio} | **Story points:** {pts} | **Sprint:** {sprint}\n")
    md.append(f"> As a **{persona}**, I want {want}, so that {so}.\n")
    md.append("**Acceptance criteria**\n")
    md.extend(f"{k}. {a}" for k, a in enumerate(ac, 1))
    md.append("")
(ROOT / "07_Jira" / "User_Stories.md").write_text("\n".join(md))
print("jira saved")
