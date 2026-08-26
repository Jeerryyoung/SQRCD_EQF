"""Build the V13 submission-lock manuscript, sequential supplement and archive."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import shutil
import subprocess
import zipfile
from pathlib import Path

import pandas as pd
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt


REPOSITORY = Path(__file__).resolve().parents[2]
PROJECT = Path(os.environ.get("SQRCD_PROJECT_ROOT", REPOSITORY))
ROOT = Path(
    os.environ.get(
        "SQRCD_ANALYSIS_ROOT",
        PROJECT / "SQRCD_scheme1_16herb_ablation_reversal_2026-07-29",
    )
)
V13 = ROOT / "生信V13"
V10 = V13  # compatibility alias for inherited helper functions
V9 = ROOT / "生信V9"
DATA = V13 / "01_data"
RESULTS = V13 / "02_results"
FIGURES = V13 / "03_figures"
MANU = V13 / "07_manuscript"
V9_SUPP = V9 / "07_manuscript" / "SQRCD_EQF_V9_supplementary_information.docx"
V9_FIG = V9 / "05_figures"
V9_EQF = V9 / "02_eqf"
V9_BUILDER = V9 / "scripts" / "16_build_v9_manuscript.py"
SOFFICE = Path(
    os.environ.get(
        "LIBREOFFICE_PATH",
        shutil.which("soffice") or r"C:\Program Files\LibreOffice\program\soffice.exe",
    )
)


def load_module(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


v9 = load_module(V9_BUILDER, "v9_builder")

TITLE = "Network robustness does not imply formula discrimination in annotation-based herbal pharmacology"
AUTHORS = "Junyi Yang a,b,1,*, Xizhong Zhao a,b,1, Ping Tang a,b, Ying Chen a,b, Qiang Zhao a,b, Jin Kang a,b, Hong Mao a,b"
AFFIL_A = "a Department of Anorectal Surgery, The Sichuan First Hospital of Traditional Chinese Medicine, Chengdu, 610031, China"
AFFIL_B = "b Department of Anorectal Surgery, Institute of Traditional Chinese Medicine, Sichuan Academy of Chinese Medicine, Chengdu, 610031, China"
CORR = "* Corresponding author: Junyi Yang, Department of Anorectal Surgery, The Sichuan First Hospital of Traditional Chinese Medicine, No. 20, Sidao Street, Qingyang District, Chengdu, Sichuan Province, 610031, China. E-mail: yangjunyi@sc2zyy.com; Tel: +86 02868890167. ORCID: 0000-0001-7145-1122."

V13_FIGURE_LEGENDS = {
    1: "Figure 1. Counterfactual benchmark and claim-control workflow. Observed formula networks entered deletion perturbation, increasingly constrained pseudo-formula nulls and herb-label identity disruption. FDI, empirical percentiles, two-sided empirical P values and BH-adjusted q values separated topology-compatible networks from annotation-level exceptions before evidence qualification.",
    2: "Figure 2. Complete SQRCD enumeration in the disease-supported universe. (A) Median retention and 5th–95th percentile envelopes are shown across 65,535 non-empty subsets. (B) Target and compound retention are displayed for each subset. (C) Disease-supported target and provisional compound FDI values are shown; 0.5 is the non-redundant upper bound.",
    3: "Figure 3. Discrimination across the harmonized cross-formula topology universe. (A) Compound and target FDI values are paired for 15 formulae. (B) Mean LOHO target retention is compared descriptively with target FDI; the star identifies SQRCD.",
    4: "Figure 4. Increasingly constrained pseudo-formula counterfactuals. Observed target FDI is compared with null medians and empirical 95% intervals under (A) herb-count-only, (B) target-degree and (C) joint target-plus-compound-degree matching. Orange points fall outside the interval; black outlines indicate BH-adjusted q < 0.05.",
    5: "Figure 5. Herb-label identity disruption. Observed target FDI is compared with null medians and empirical 95% intervals after endpoints were reassigned while retaining herb edge counts and global endpoint multisets. Only BH-adjusted q values are printed for outside-interval formulae; black outlines indicate q < 0.05.",
}

REFERENCES = [
    "1. Lee WY, Lee CY, Kim YS, Kim CE. The methodological trends of traditional herbal medicine employing network pharmacology. Biomolecules. 2019;9(8):362. doi:10.3390/biom9080362.",
    "2. Zhang R, Zhu X, Bai H, Ning K. Network pharmacology databases for traditional Chinese medicine: review and assessment. Front Pharmacol. 2019;10:123. doi:10.3389/fphar.2019.00123.",
    "3. Fan M, Jin C, Li D, Deng Y, Yao L, Chen Y, et al. Multi-level advances in databases related to systems pharmacology in traditional Chinese medicine: a 60-year review. Front Pharmacol. 2023;14:1289901. doi:10.3389/fphar.2023.1289901.",
    "4. Ru J, Li P, Wang J, Zhou W, Li B, Huang C, et al. TCMSP: a database of systems pharmacology for drug discovery from herbal medicines. J Cheminform. 2014;6:13. doi:10.1186/1758-2946-6-13.",
    "5. Wu Y, Zhang F, Yang K, Fang S, Bu D, Li H, et al. SymMap: an integrative database of traditional Chinese medicine enhanced by symptom mapping. Nucleic Acids Res. 2019;47(D1):D1110-D1117. doi:10.1093/nar/gky1021.",
    "6. Yang P, Lang J, Li H, Lu J, Lin H, Tian G, et al. TCM-Suite: a comprehensive and holistic platform for traditional Chinese medicine component identification and network pharmacology analysis. iMeta. 2022;1(4):e47. doi:10.1002/imt2.47.",
    "7. Liu Y, Li X, Chen C, Ding N, Zheng P, Chen X, et al. TCMNPAS: a comprehensive analysis platform integrating network formulaology and network pharmacology for exploring traditional Chinese medicine. Chin Med. 2024;19(1):50. doi:10.1186/s13020-024-00924-y.",
    "8. Wang A, Peng H, Wang Y, Zhang H, Cheng C, Zhao J, et al. NP-TCMtarget: a network pharmacology platform for exploring mechanisms of action of traditional Chinese medicine. Brief Bioinform. 2025;26(1):bbaf078. doi:10.1093/bib/bbaf078.",
    "9. Traditional and Complementary Medicine Division, Ministry of Health Malaysia. Traditional and complementary medicine formulary. Version 1.0 [Internet]. Putrajaya: Ministry of Health Malaysia; 2026 [cited 2026 Aug 4]. Available from: https://hq.moh.gov.my/tcm/en/index.php/gp-formulary.",
    "10. Gao K, Liu L, Lei S, Li Z, Huo P, Wang Z, et al. HERB 2.0: an updated database integrating clinical and experimental evidence for traditional Chinese medicine. Nucleic Acids Res. 2025;53(D1):D1404-D1414. doi:10.1093/nar/gkae1037.",
    "11. Zhang Y, Li X, Shi Y, Chen T, Xu Z, Wang P, et al. ETCM v2.0: an update with comprehensive resource and rich annotations for traditional Chinese medicine. Acta Pharm Sin B. 2023;13(6):2559-2571. doi:10.1016/j.apsb.2023.03.012.",
    "12. Kim S, Chen J, Cheng T, Gindulyte A, He J, He S, et al. PubChem in 2021: new data content and improved web interfaces. Nucleic Acids Res. 2021;49(D1):D1388-D1395. doi:10.1093/nar/gkaa971.",
    "13. Zdrazil B, Felix E, Hunter F, Manners EJ, Blackshaw J, Corbett S, et al. The ChEMBL database in 2023: a drug discovery platform spanning multiple bioactivity data types and time periods. Nucleic Acids Res. 2024;52(D1):D1180-D1192. doi:10.1093/nar/gkad1004.",
    "14. Liu T, Hwang L, Burley SK, Nitsche CI, Southan C, Walters WP, et al. BindingDB in 2024: a FAIR knowledgebase of protein-small molecule binding data. Nucleic Acids Res. 2025;53(D1):D1633-D1644. doi:10.1093/nar/gkae1075.",
    "15. Ochoa D, Hercules A, Carmona M, Suveges D, Baker J, Malangone C, et al. The next-generation Open Targets Platform: reimagined, redesigned, rebuilt. Nucleic Acids Res. 2023;51(D1):D1353-D1359. doi:10.1093/nar/gkac1046.",
    "16. Shapley LS. A value for n-person games. In: Kuhn HW, Tucker AW, editors. Contributions to the theory of games. Vol. II. Princeton (NJ): Princeton University Press; 1953. p. 307-317.",
    "17. Phipson B, Smyth GK. Permutation P-values should never be zero: calculating exact P-values when permutations are randomly drawn. Stat Appl Genet Mol Biol. 2010;9:Article39. doi:10.2202/1544-6115.1585.",
    "18. Benjamini Y, Hochberg Y. Controlling the false discovery rate: a practical and powerful approach to multiple testing. J R Stat Soc Series B Stat Methodol. 1995;57(1):289-300. doi:10.1111/j.2517-6161.1995.tb02031.x.",
    "19. Cohen J. A coefficient of agreement for nominal scales. Educ Psychol Meas. 1960;20(1):37-46. doi:10.1177/001316446002000104.",
    "20. Barrett T, Troup DB, Wilhite SE, Ledoux P, Evangelista C, Kim IF, et al. NCBI GEO: archive for functional genomics data sets-10 years on. Nucleic Acids Res. 2011;39(Database issue):D1005-D1010. doi:10.1093/nar/gkq1184.",
    "21. Xi C, Hong Y, Chen B, Xie X, Liu W, Qian Q, et al. Characterization of circular RNA expression profiles in colon specimens of patients with slow transit constipation. Dis Markers. 2022;2022:3653363. doi:10.1155/2022/3653363.",
    "22. Robinson MD, McCarthy DJ, Smyth GK. edgeR: a Bioconductor package for differential expression analysis of digital gene expression data. Bioinformatics. 2010;26(1):139-140. doi:10.1093/bioinformatics/btp616.",
    "23. Chen Y, Lun ATL, Smyth GK. From reads to genes to pathways: differential expression analysis of RNA-seq experiments using Rsubread and the edgeR quasi-likelihood pipeline. F1000Res. 2016;5:1438. doi:10.12688/f1000research.8987.2.",
    "24. Ritchie ME, Phipson B, Wu D, Hu Y, Law CW, Shi W, et al. limma powers differential expression analyses for RNA-sequencing and microarray studies. Nucleic Acids Res. 2015;43(7):e47. doi:10.1093/nar/gkv007.",
    "25. Soiland-Reyes S, Sefton P, Crosas M, Castro LJ, Coppens F, Fernandez JM, et al. Packaging research artefacts with RO-Crate. Data Sci. 2022;5(2):97-138. doi:10.3233/DS-210053.",
]


def p(doc: Document, text: str = "", center: bool = False):
    paragraph = doc.add_paragraph(text)
    if center:
        paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    return paragraph


def h(doc: Document, text: str, level: int = 1):
    paragraph = doc.add_paragraph()
    run = paragraph.add_run(text); run.bold = True; run.font.size = Pt(13 if level == 1 else 12)
    return paragraph


def add_figure(doc: Document, filename: str, width: float = 6.5, legend: str | None = None):
    paragraph = doc.add_paragraph(); paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    paragraph.add_run().add_picture(str(FIGURES / filename), width=Inches(width))
    paragraph.paragraph_format.space_after = Pt(2)
    paragraph.paragraph_format.keep_with_next = bool(legend)
    if legend:
        caption = doc.add_paragraph()
        caption.paragraph_format.line_spacing = 1.0
        caption.paragraph_format.space_before = Pt(2)
        caption.paragraph_format.space_after = Pt(8)
        caption.paragraph_format.keep_together = True
        label, remainder = legend.split(".", 1)
        label_run = caption.add_run(label + ".")
        label_run.bold = True
        body_run = caption.add_run(remainder)
        for run in (label_run, body_run):
            run.font.name = "Times New Roman"
            run.font.size = Pt(9)


def add_supplementary_figure(
    doc: Document,
    title: str,
    image: Path,
    caption: str,
    width: float = 9.55,
    force_page_break: bool = True,
):
    """Place a supplementary figure and its complete legend on the same page."""
    if force_page_break:
        doc.add_page_break()
    image_paragraph = doc.add_paragraph()
    image_paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    image_paragraph.paragraph_format.keep_with_next = True
    image_paragraph.paragraph_format.space_after = Pt(3)
    image_paragraph.add_run().add_picture(str(image), width=Inches(width))
    legend_paragraph = doc.add_paragraph()
    legend_paragraph.paragraph_format.line_spacing = 1.0
    legend_paragraph.paragraph_format.space_before = Pt(2)
    legend_paragraph.paragraph_format.space_after = Pt(4)
    legend_paragraph.paragraph_format.keep_together = True
    label, short_title = [part.strip() for part in title.split("|", 1)]
    label_run = legend_paragraph.add_run(label + ". ")
    label_run.bold = True
    body_run = legend_paragraph.add_run(short_title.rstrip(".") + ". " + caption)
    for run in (label_run, body_run):
        run.font.name = "Arial"
        run.font.size = Pt(9)


def add_equation(doc: Document, text: str):
    paragraph = p(doc, text, center=True)
    for run in paragraph.runs:
        run.italic = True
    paragraph.paragraph_format.space_before = Pt(3); paragraph.paragraph_format.space_after = Pt(3)


def add_page_number(section):
    """Insert a PAGE field in the section footer."""
    paragraph = section.footer.paragraphs[0]
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = paragraph.add_run()
    begin = v9.OxmlElement("w:fldChar")
    begin.set(v9.qn("w:fldCharType"), "begin")
    instruction = v9.OxmlElement("w:instrText")
    instruction.set(v9.qn("xml:space"), "preserve")
    instruction.text = " PAGE "
    end = v9.OxmlElement("w:fldChar")
    end.set(v9.qn("w:fldCharType"), "end")
    run._r.extend([begin, instruction, end])


def style_main(doc: Document):
    normal = doc.styles["Normal"]
    normal.font.name = "Times New Roman"; normal.font.size = Pt(12)
    normal.paragraph_format.line_spacing = 2; normal.paragraph_format.space_after = Pt(6)
    for section in doc.sections:
        section.top_margin = Inches(1); section.bottom_margin = Inches(1)
        section.left_margin = Inches(1); section.right_margin = Inches(1)
        add_page_number(section)
        line = v9.OxmlElement("w:lnNumType")
        line.set(v9.qn("w:countBy"), "1"); line.set(v9.qn("w:restart"), "newPage"); line.set(v9.qn("w:distance"), "360")
        section._sectPr.append(line)


def key_results():
    return json.loads((RESULTS / "v10_key_results.json").read_text(encoding="utf-8"))


def build_main() -> Path:
    key = key_results()
    nulls = pd.read_csv(RESULTS / "v10_target_fdi_all_nulls.csv")
    dual_sq = nulls[(nulls.null_name == "target_plus_compound_degree") & (nulls.formula_id == "F000")].iloc[0]
    perm_sq = nulls[(nulls.null_name == "herb_label_permutation") & (nulls.formula_id == "F000")].iloc[0]
    doc = Document(); style_main(doc)
    title = p(doc, TITLE, center=True); title.runs[0].bold = True; title.runs[0].font.size = Pt(16)
    for line in ["", AUTHORS, "", AFFIL_A, AFFIL_B, "", CORR, "1 These authors contributed equally to this work.", ""]:
        p(doc, line, center=True)

    doc.add_page_break()

    h(doc, "Abstract")
    p(doc, (
        "Network robustness is often used to support formula-level mechanisms in annotation-based herbal pharmacology, but robustness does not establish that a network discriminates an observed formula from counterfactual alternatives. We tested this distinction using Shenqi Runchang Decoction (SQRCD) and 14 fixed-composition traditional Chinese medicine formulae. The analysis combined complete enumeration of 65,535 non-empty SQRCD subformulae, an annotation-level Formula Discrimination Index (FDI), leave-one-herb-out (LOHO) retention, three increasingly constrained pseudo-formula nulls, herb-label permutation and an Evidence Qualification Framework (EQF). Target FDI was lower than compound FDI in all 15 formulae despite a median LOHO target retention of 0.909. For each formula, 15,000 null instances were generated under herb-count-only, target-degree and joint target-plus-compound-degree matching. Fourteen, 14 and 12 formulae, respectively, remained inside their empirical 95% target-FDI intervals. Under the joint-degree null, SQRCD exceeded the interval (two-sided empirical P = 0.030) but not after Benjamini-Hochberg correction across 15 formulae (q = 0.150); F007 and F020 remained significant. Nine formulae, including SQRCD, remained inside the 15,000-replicate herb-label permutation interval. These counterfactuals show that much of the apparent formula-level signal is compatible with annotation topology, while reproducible exceptions identify networks requiring independent investigation rather than automatic mechanistic interpretation."
    ))
    p(doc, "Keywords: annotation topology; counterfactual benchmark; formula discrimination; herbal pharmacology; network robustness; pseudo-formula")

    h(doc, "Introduction")
    p(doc, "Network pharmacology has made multi-component herbal-formula analysis technically accessible, but its dominant outputs—large target sets, hub genes, enrichment profiles and robustness to component deletion—are highly sensitive to database coverage and annotation density [1-8]. These summaries describe an implemented network. They do not, by themselves, show that the network is specific to the observed formula.")
    p(doc, "The distinction between robustness and discrimination is central. Robustness asks whether an output persists after perturbing an observed formula. Discrimination asks whether the observed formula separates from plausible alternatives after controlling for formula size and annotation topology. If robustness represented formula specificity, real formulae should separate from topology-matched counterfactuals. If they do not, the same apparently coherent signal can be generated without preserving the original composition.")
    p(doc, "We previously organized evidence into an Evidence Qualification Framework (EQF), which separates formula identity, preparation chemistry, chemical reconstruction, target provenance, human context, genetics, perturbation identifiability and structural eligibility. Here EQF is not the primary result. It is the claim-control layer applied after a counterfactual test of annotation-network discrimination.")
    p(doc, "We used SQRCD as the primary case study and 14 independently specified fixed-composition formulae as a cross-formula benchmark. The study combined exhaustive subformula enumeration, FDI, exact Shapley annotation attribution, annotation perturbation, three nested pseudo-formula nulls, identity-disrupting label permutation and paired evidence-state assessment. All conclusions are restricted to annotation topology and claim eligibility; none estimates clinical efficacy, herbal compatibility, systemic exposure or target engagement.")
    add_figure(doc, "Figure1_concept_robustness_vs_discrimination.png")

    h(doc, "Methods")
    h(doc, "Study design and interpretive boundary", 2)
    p(doc, "The prespecified inferential contrast was observed formula versus counterfactual annotation network. SQRCD supplied the exhaustive 16-herb case study. Fourteen external formula identities that passed composition and mapping gates supplied a cross-formula portability benchmark. The benchmark evaluates whether the same topology procedures operate across formulae; it is not an independent clinical validation cohort.")

    h(doc, "Formula identity and annotation reconstruction", 2)
    p(doc, "SQRCD identity, processing state, daily crude-drug mass and preparation instructions were locked before analysis. Comparator identities were established from the government formulary and HERB 2.0, while ETCM v2.0 supplied harmonized herb-level topology rather than redefining formula membership [9-11]. Candidate compounds were reconciled across TCMSP, SymMap and related records, with PubChem used for available entity normalization [4-6,12]. Target provenance was stratified using experimental and curated resources including ChEMBL, BindingDB and Open Targets [13-15]. The same herb identifiers, edge tables and entity-resolution rules were applied across all formulae.")

    h(doc, "Complete subformula enumeration and annotation metrics", 2)
    p(doc, "All 65,535 non-empty subsets of the 16-herb SQRCD formula were enumerated. For cross-formula analysis, each node was represented as the union of annotations contributed by retained herbs. Conventional summaries included node and edge counts, bipartite density, mean and minimum LOHO retention, multi-herb node fraction and unique-node fraction. Exact Shapley values quantified average marginal annotation coverage across all formula backgrounds [16]; they do not estimate therapeutic contribution.")

    h(doc, "Formula Discrimination Index", 2)
    p(doc, "Let F contain n herbs and let A(F) be the union of annotated nodes. For node u, rᵤ is the number of herbs supporting u. After uniformly removing k herbs, the probability that u remains covered is")
    add_equation(doc, "pᵤ(k) = 1 − C(n − rᵤ, k) / C(n, k), with the numerator defined as 0 when k > n − rᵤ.")
    p(doc, "The exact mean retention curve is")
    add_equation(doc, "R(k) = |A(F)|⁻¹ ∑u∈A(F) pᵤ(k),  k = 0, …, n.")
    p(doc, "FDI is one minus the trapezoidal area under R(k) against the removed fraction k/n:")
    add_equation(doc, "FDI = 1 − (1/n)[R(0)/2 + ∑k=1,…,n−1 R(k) + R(n)/2].")
    p(doc, "For a non-redundant union in which every node is supported by one herb, R(k)=1−k/n, the area is 0.5 and FDI reaches its upper bound of 0.5. Cross-herb sharing increases R(k) and therefore cannot increase FDI above 0.5. FDI measures annotation-level discrimination, not efficacy.")

    h(doc, "Hierarchical pseudo-formula counterfactuals", 2)
    p(doc, "Three nulls were generated independently for every observed formula, each with 15,000 replicates and the same herb count. All replacement herbs were drawn from the global universe containing at least one compound or target annotation; observed formula members were excluded, replacement was without repetition within a pseudo-formula, and reuse across replicates was allowed.")
    p(doc, "Null 1 sampled eligible herbs uniformly without replacement and therefore controlled only formula size. Null 2 matched target annotation degree. Real herbs were processed from highest to lowest target degree. At each draw, remaining candidates were ranked by absolute target-degree difference; the linear 10th percentile of the remaining distance distribution was calculated, and one candidate was sampled uniformly from distances no greater than the larger of the minimum distance and that percentile. The selected candidate was then removed from the within-formula pool.")
    p(doc, "Null 3 jointly matched target and compound degree. Target and compound degrees were transformed as log(1+degree) and standardized separately over the coordinate universe. Euclidean distance in the two standardized dimensions replaced absolute target-degree distance; the same nearest-decile sampling rule and without-replacement constraint were used. Locked herbs lacking an annotation edge received zero-degree coordinates but were not added to the replacement pool. Seeds were 20260835 for count-only, 20260824 for target-degree and 20260846 for joint-degree matching. Candidate-pool audits are supplied in Supplementary Table S33 and the machine-readable matching audit.")

    h(doc, "Herb-label permutation", 2)
    p(doc, "The identity-disruption null permuted compound and target node endpoints across herb labels while retaining each herb's observed edge count and the global endpoint multiset. Fifteen thousand independently seeded networks were evaluated across all 15 formulae. This procedure preserves annotation margins but disrupts the original herb-node assignment.")

    h(doc, "Empirical inference and convergence", 2)
    p(doc, "For observed statistic T and B null replicates, one-sided tail probabilities used the plus-one correction. The two-sided empirical value was Pₑₘₚ = min{1, 2 min[(1 + ∑I(Tₙᵤₗₗ ≥ Tₒᵦₛ))/(B + 1), (1 + ∑I(Tₙᵤₗₗ ≤ Tₒᵦₛ))/(B + 1)]} [17]. Benjamini-Hochberg false discovery rate (BH-FDR) adjustment was applied separately to the 15 formula-level target-FDI tests within each null family [18]. Empirical 2.5th–97.5th percentile intervals and empirical percentiles were retained as descriptive outputs. Convergence was evaluated at the first 1,000, 5,000, 10,000 and 15,000 seeded replicates.")

    h(doc, "Evidence-state reproducibility and human-context audit", 2)
    p(doc, "Two independently completed 750-item assessments used the same locked dossiers and four states: qualified, partially qualified, not estimable and stopped. Unweighted Cohen κ was used because stopped and not estimable are distinct process states rather than adjacent ordinal levels [19]. Public Gene Expression Omnibus datasets were treated as disease context, not formula intervention evidence [20-24]. The contextual analyses and the stopped-versus-not-estimable decision rules are retained in the expanded Supplementary Information.")

    h(doc, "Software and provenance", 2)
    p(doc, "Exact set algebra was implemented with integer bitsets and checked against the set-based implementation to a tolerance of 1×10⁻¹². Random seeds, full null replicates, summaries, figure-source data, scripts, environment information and checksums are included in the accompanying data package. Research-object provenance follows RO-Crate principles [25].")

    h(doc, "Results")
    h(doc, "High deletion robustness coexisted with limited formula discrimination", 2)
    p(doc, f"Across all 15 formulae, target FDI was lower than compound FDI. Median target FDI was {key['target_fdi_median']:.3f}, compared with a median compound FDI of {key['compound_fdi_median']:.3f}; median mean LOHO target retention remained {key['target_mean_loho_retention_median']:.3f}. In the harmonized cross-formula topology, SQRCD had target FDI {key['sqrcd_target_fdi']:.3f} and mean LOHO target retention {key['sqrcd_target_mean_loho_retention']:.3f}. Network size was only descriptively associated with target FDI, whereas the stronger redundancy-FDI relation reflected the construction of the union-coverage metric and was treated as structural decomposition rather than independent validation.")
    add_figure(doc, "Figure2_formula_discrimination_landscape.png")

    h(doc, "Complete SQRCD subsets separated local robustness from global composition sensitivity", 2)
    p(doc, "Across the 65,535 non-empty SQRCD subformulae, disease-supported target annotations decayed more slowly than provisional compound annotations. The disease-supported target FDI was 0.352, compared with compound FDI 0.451. Among the 12,870 subformulae retaining eight herbs, 16.8% still retained at least 80% of full-formula target coverage. These results extend the LOHO observation across the full subset lattice and show that high local retention is not equivalent to strong composition discrimination.")
    add_figure(doc, "Figure3_complete_subformula_FDI.png")

    h(doc, "Increasingly constrained pseudo-formula nulls reproduced most observed target-FDI values", 2)
    p(doc, "Under herb-count-only and target-degree matching, 14 of 15 observed target-FDI values lay within their formula-specific empirical 95% intervals. F020 (Yang-Xin-Tang) exceeded the upper interval in both nulls and remained significant after BH correction (q = 0.008 and q = 0.022, respectively). The nulls therefore did not force every real formula toward the counterfactual distribution.")
    p(doc, f"Joint target-plus-compound-degree matching was more restrictive: 12 of 15 formulae remained inside their intervals. SQRCD, F007 and F020 exceeded the upper limits. SQRCD had empirical P = {dual_sq.empirical_p_two_sided:.3f}, but its q value was {dual_sq.bh_fdr:.3f}; only F007 (q = 0.004) and F020 (q = 0.002) remained significant. Thus SQRCD showed a nominal joint-degree deviation, but the evidence did not survive the prespecified 15-formula family correction.")
    add_figure(doc, "Figure4_hierarchical_pseudo_formula_nulls.png")

    h(doc, "Identity disruption retained target-FDI compatibility for nine formulae and identified reproducible exceptions", 2)
    p(doc, f"Nine of 15 observed target-FDI values, including SQRCD (empirical P = {perm_sq.empirical_p_two_sided:.3f}, q = {perm_sq.bh_fdr:.3f}), remained within the herb-label permutation interval. Six formulae lay outside: F001, F002, F005, F012, F013 and F020. Five remained significant after BH correction; F002 did not (q = 0.101). These exceptions demonstrate that the procedure can identify composition-dependent annotation architecture, but they do not establish pharmacological specificity.")
    p(doc, "Interval classifications were unchanged from 5,000 through 15,000 replicates for all four null families; the label-permutation count changed from 10 at 1,000 replicates to nine at 5,000 and then stabilized. The principal conclusions were therefore not driven by the final increment in simulation size.")
    add_figure(doc, "Figure5_herb_label_permutation_null.png")

    h(doc, "EQF retained only claims supported after counterfactual testing", 2)
    p(doc, "Formula identity and annotation-topology modules remained usable, but preparation-matched chemistry, causal human evidence, a formula-specific perturbation signature and structural pair eligibility were incomplete or not estimable. The paired assessment had 689/750 exact four-state agreements (91.9%; κ=0.847). The structural domain had 0/60 exact agreements because stopped and not estimable were used systematically differently; analytically collapsing those unavailable states increased sensitivity-analysis agreement to 749/750 but did not constitute re-rating or adjudication.")

    h(doc, "Discussion")
    p(doc, "The principal finding is that robustness and discrimination are not interchangeable properties of an annotation network. SQRCD and its comparators could retain most targets after deletion of one herb while remaining close to pseudo-formulae with similar network dimensions. This directly tests a premise that conventional network-pharmacology workflows often leave implicit: if a formula-level signal is specific, it should survive comparison with topology-controlled alternatives.")
    p(doc, "The hierarchical nulls sharpen this conclusion. Formula-size control alone reproduced 14 of 15 observed values, and adding target-degree constraints did not alter that count. Joint target-plus-compound-degree matching reduced the count to 12, showing that stronger counterfactual design can reveal deviations hidden by a simpler null. The SQRCD deviation was nominal rather than FDR-stable, whereas F007 and F020 remained significant. These results argue against an indiscriminate negative conclusion: counterfactual benchmarking can distinguish ordinary topology-compatible networks from candidates with reproducible composition-dependent structure.")
    p(doc, "The label-permutation experiment addressed a different question. It retained degree margins while breaking herb-node identity. Compatibility of SQRCD and eight other formulae with this null indicates that part of their observed discrimination pattern can persist without preserving the original annotation assignment. Conversely, the five FDR-stable exceptions deserve independent, preferably cross-database and preparation-aware investigation. An exception is a prioritization signal, not validation of efficacy or mechanism.")
    p(doc, "The implications extend beyond traditional Chinese medicine. Any annotation-based polypharmacology analysis in which multiple components converge on highly connected targets can show the same failure mode. Natural-product mixtures, drug-target knowledge graphs, pathway-enrichment analyses and other multi-component interventions can appear robust because of redundancy in the annotation system rather than specificity of the intervention. Counterfactual matching should therefore accompany robustness reporting whenever formula- or intervention-level claims are made.")
    p(doc, "FDI provides a transparent summary of the complete deletion curve, but it is intentionally narrow. Its association with multi-component support is partly mathematical, and its 0.5 upper bound follows from the non-redundant union case. FDI should be interpreted together with the full retention curve, null distributions, empirical percentiles and evidence quality. Shapley values likewise quantify marginal annotation coverage and do not estimate herbal compatibility or therapeutic contribution.")
    p(doc, "Several limitations remain. All formulae were reconstructed within one database ecosystem. The nearest-decile matching rule and two-dimensional standardized distance are explicit but not uniquely privileged choices. Literature frequency, disease-specific degree, database-source count, preparation chemistry and measured exposure were not jointly matched. The 15-formula test family is small, and empirical tests are conditional on the implemented herb universe rather than a population-sampling process. Finally, disease transcriptomes do not substitute for formula perturbation data. These limitations constrain biological interpretation but do not invalidate the counterfactual topology comparison.")
    p(doc, "EQF is therefore best viewed as the downstream claim-control layer. A technically stable network should enter mechanistic interpretation only if it also discriminates the observed formula from suitable counterfactuals and passes preparation, provenance, human-context and task-identifiability gates. This ordering prevents precise downstream simulation from amplifying an imprecisely justified pair.")

    h(doc, "Conclusion")
    p(doc, "Network robustness did not imply formula discrimination across 15 fixed-composition herbal formulae. Most observed target-FDI values were compatible with increasingly constrained pseudo-formulae, and nine remained compatible after herb-label identity disruption. FDR-stable exceptions showed that the framework can detect composition-dependent annotation structure, but these signals require independent biological evidence. Counterfactual discrimination followed by evidence qualification offers a reproducible way to prevent annotation topology from being mistaken for a validated mechanism.")

    h(doc, "References")
    for reference in REFERENCES: p(doc, reference)
    h(doc, "Acknowledgements")
    p(doc, "The authors acknowledge the public databases, source studies and software resources that made these secondary computational analyses possible.")
    h(doc, "Author contributions")
    p(doc, "Junyi Yang: Conceptualization, Data curation, Formal analysis, Funding acquisition, Investigation, Methodology, Project administration, Resources, Supervision, Visualization, Writing-original draft, Writing-review & editing. Xizhong Zhao: Conceptualization, Data curation, Formal analysis, Funding acquisition, Investigation, Methodology, Project administration, Resources, Supervision, Visualization, Writing-original draft, Writing-review & editing. Ping Tang: Data curation, Formal analysis, Writing-original draft. Ying Chen: Data curation, Formal analysis, Writing-original draft, Writing-review & editing. Qiang Zhao: Data curation, Supervision, Writing-original draft. Jin Kang: Data curation, Supervision, Writing-original draft. Hong Mao: Data curation, Formal analysis, Methodology, Project administration, Supervision, Writing-original draft, Writing-review & editing.")
    h(doc, "Funding")
    p(doc, "This work was supported by the National Project for Prominent Traditional Chinese Medicine Specialties, Sichuan Provincial Department of Science and Technology (2024YFFK0044), and the Fundamental Research Funds for Public Welfare Research Institutes of Sichuan Province (2025-4-850).")
    h(doc, "Data availability")
    p(doc, "All data underlying the findings are provided in the manuscript, the expanded Supplementary Information and the accompanying SQRCD_counterfactual_benchmark_V13_data_and_code.zip archive. The versioned archive is reserved at https://doi.org/10.5281/zenodo.22103254, and the project code repository is available at https://github.com/Jeerryyoung/SQRCD_EQF. The accompanying archive contains the complete counterfactual replicate metrics, empirical summaries, convergence results, matching audit, figure-source data, scripts, environment information and checksums. Third-party records are redistributed only where permitted; source identifiers and processing code are provided for reconstruction.")
    h(doc, "Ethics declarations")
    h(doc, "Ethics approval", 2); p(doc, "No new ethics approval was required because this study used publicly available, de-identified transcriptomic, annotation and database-derived records only.")
    h(doc, "Consent to participate", 2); p(doc, "Not applicable. No new participants were recruited.")
    h(doc, "Consent for publication", 2); p(doc, "Not applicable. The manuscript contains no identifiable individual-level data, personal images or case details.")
    h(doc, "Competing interests", 2); p(doc, "The authors declare no competing interests.")
    h(doc, "Figure legends")
    legends = [
        "Figure 1. Robustness and discrimination are separate claims. The workflow contrasts observed formulae with deletion variants and topology-matched counterfactuals before evidence qualification.",
        "Figure 2. Annotation-level discrimination across 15 fixed-composition formulae. (A) Compound and target FDI values are paired within formulae. (B) Mean LOHO target retention and (C) target-node count are compared descriptively with target FDI. Point colour and size encode formula size; stars identify SQRCD.",
        "Figure 3. Complete SQRCD subformula enumeration. (A) Median compound and disease-supported target retention with 5th-95th percentile envelopes across all 65,535 non-empty subsets. (B) Crude-mass-weighted sensitivity. (C) Target and compound FDI; 0.5 is the non-redundant upper bound.",
        "Figure 4. Increasingly constrained pseudo-formula counterfactuals. Observed target FDI is compared with formula-specific null medians and empirical 95% intervals under (A) herb-count-only, (B) target-degree and (C) joint target-plus-compound-degree matching. Orange points fall outside the interval; black outlines indicate BH-FDR below 0.05.",
        "Figure 5. Herb-label permutation null. Observed target FDI is compared with null medians and empirical 95% intervals after node endpoints were reassigned while retaining herb-specific edge counts and the global endpoint multiset. Outside-interval formulae are annotated with empirical percentile and BH-adjusted q value.",
    ]
    for legend in legends: p(doc, legend)
    v9.clean_document(doc)
    v9.set_alt_texts(doc, ["Conceptual counterfactual workflow.", "Cross-formula FDI, robustness and network-size comparison.", "Complete SQRCD subformula retention and FDI.", "Three hierarchical pseudo-formula null comparisons.", "Herb-label permutation null comparison."])
    out = MANU / "SQRCD_EQF_V10_main_manuscript.docx"; doc.save(out); return out


def target_null_table(null_name: str) -> pd.DataFrame:
    data = pd.read_csv(RESULTS / "v10_target_fdi_all_nulls.csv")
    return data[data.null_name == null_name][["formula_id", "formula_name_en", "observed", "null_median", "null_q025", "null_q975", "empirical_percentile", "empirical_p_two_sided", "bh_fdr", "within_95"]]


DISPLAY_HEADERS = {
    "formula id": "Formula ID",
    "formula name": "Formula name",
    "formula name en": "Formula name",
    "compound fdi": "Compound FDI",
    "target fdi": "Target FDI",
    "compound mean loho": "Mean compound LOHO retention",
    "target mean loho": "Mean target LOHO retention",
    "compound multiherb": "Multi-herb compound fraction",
    "target multiherb": "Multi-herb target fraction",
    "compound n nodes": "Compound nodes",
    "target n nodes": "Target nodes",
    "compound unique fraction": "Unique compound fraction",
    "target unique fraction": "Unique target fraction",
    "observed": "Observed target FDI",
    "null median": "Null median",
    "null q025": "Null 2.5th percentile",
    "null q975": "Null 97.5th percentile",
    "empirical percentile": "Empirical percentile",
    "empirical p two sided": "Two-sided empirical P",
    "bh fdr": "BH-adjusted q",
    "within 95": "Within empirical 95% interval",
    "null name": "Null model",
    "replicates": "Replicates",
    "formulae within 95": "Formulae within empirical 95% interval",
    "sqrcd empirical p two sided": "SQRCD two-sided empirical P",
    "sqrcd bh fdr": "SQRCD BH-adjusted q",
    "node type": "Node type",
    "spearman rho with fdi": "Spearman ρ with FDI",
    "nominal p exploratory": "Exploratory nominal P",
    "matching rule": "Matching rule",
    "candidate universe n": "Candidate-universe herbs",
    "observed herbs": "Observed herbs",
    "initial eligible min": "Initial eligible minimum",
    "initial eligible median": "Initial eligible median",
    "initial eligible max": "Initial eligible maximum",
    "included identity gate": "Passed identity gate",
    "usable for agreement": "Usable for agreement",
    "cohen k unweighted": "Unweighted Cohen κ",
    "unweighted cohen k": "Unweighted Cohen κ",
}


def pretty_frame(frame: pd.DataFrame) -> pd.DataFrame:
    """Convert machine-oriented fields to publication-facing labels and values."""
    out = frame.copy()
    original = list(out.columns)
    renamed = {}
    for column in original:
        key = str(column).strip().replace("_", " ").lower()
        renamed[column] = DISPLAY_HEADERS.get(key, str(column).replace("_", " ").strip())
    out = out.rename(columns=renamed)

    for old_name, display_name in renamed.items():
        series = out[display_name]
        key = str(old_name).strip().replace("_", " ").lower()
        if key in {"within 95", "included identity gate", "usable for agreement"}:
            out[display_name] = series.map(lambda value: "Yes" if str(value).lower() in {"1", "1.0", "true"} else "No")
        elif key in {"empirical p two sided", "sqrcd empirical p two sided", "nominal p exploratory"}:
            out[display_name] = series.map(lambda value: "<0.001" if pd.notna(value) and float(value) < 0.001 else value)
        elif key in {"bh fdr", "sqrcd bh fdr"}:
            out[display_name] = series.map(lambda value: "<0.001" if pd.notna(value) and float(value) < 0.001 else value)
        elif series.dtype == bool:
            out[display_name] = series.map({True: "Yes", False: "No"})

    out = out.replace({True: "Yes", False: "No", "True": "Yes", "False": "No"})
    value_labels = {
        "herb_count_only": "Herb count only",
        "target_degree": "Target-degree matched",
        "target_plus_compound_degree": "Target-plus-compound-degree matched",
        "herb_label_permutation": "Herb-label permutation",
        "target degree": "Target-degree matched",
        "target plus compound degree": "Target-plus-compound-degree matched",
    }
    return out.replace(value_labels)


def convergence_table() -> pd.DataFrame:
    data = pd.read_csv(RESULTS / "v10_null_replicate_convergence.csv")
    rows = []
    for (null_name, replicates), group in data.groupby(["null_name", "replicates"], sort=False):
        sq = group[group.formula_id == "F000"].iloc[0]
        rows.append({"null_name": null_name, "replicates": replicates, "formulae_within_95": int(group.within_95.sum()), "sqrcd_empirical_p_two_sided": sq.empirical_p_two_sided, "sqrcd_bh_fdr": sq.bh_fdr})
    return pd.DataFrame(rows)


def matching_summary() -> pd.DataFrame:
    data = pd.read_csv(RESULTS / "v10_pseudo_formula_matching_audit.csv")
    return data.groupby(["formula_id", "formula_name_en", "matching_rule"], as_index=False).agg(candidate_universe_n=("candidate_universe_n", "min"), observed_herbs=("observed_herb", "count"), initial_eligible_min=("initial_eligible_n", "min"), initial_eligible_median=("initial_eligible_n", "median"), initial_eligible_max=("initial_eligible_n", "max"))


def build_supplement() -> Path:
    source = Document(V9_SUPP); old = [v9.table_to_df(table) for table in source.tables]
    doc = Document(); v9.configure_supplement(doc)
    title = doc.add_paragraph(); title.alignment = WD_ALIGN_PARAGRAPH.CENTER; run = title.add_run("Supplementary Information"); run.bold = True; run.font.size = Pt(18)
    subtitle = doc.add_paragraph(); subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER; subtitle.add_run(TITLE).bold = True
    doc.add_paragraph("This expanded supplement retains the auditable identity, evidence-tier, subformula, perturbation, context and assessor records from the preceding evidence-qualified analysis and adds the full counterfactual benchmark specification.")

    doc.add_heading("Supplementary Methods", 1)
    doc.add_heading("Counterfactual hierarchy and replacement universe", 2)
    doc.add_paragraph("Each pseudo-formula retained the observed number of herbs. The replacement universe comprised canonical herbs with at least one compound or target edge. Observed formula members were excluded. Sampling was without replacement within a replicate and independent across replicates. Null 1 sampled uniformly. Null 2 used absolute target-degree distance. Null 3 used Euclidean distance after separate z-standardization of log(1+target degree) and log(1+compound degree).")
    doc.add_heading("Nearest-decile matching algorithm", 2)
    doc.add_paragraph("For target-degree matching, observed herbs were processed from highest to lowest target degree. For joint-degree matching, they were processed by descending target-plus-compound degree. At each draw, already selected replacements were removed; the linear 10th percentile of remaining distances was calculated; eligibility required distance no greater than max(minimum distance, 10th percentile); and one eligible candidate was selected uniformly. This rule is the rule implemented in code, not a post hoc reconstruction.")
    doc.add_heading("Algorithm S1 | Pseudo-formula generation", 2)
    for line in [
        "Input: locked formula H, annotated replacement universe U, matching rule M, replicates B.",
        "1. Set U* = U ∖ H.",
        "2. For b = 1,…,B, initialize selected set S = ∅.",
        "3. Process observed herbs in descending rule-specific degree order.",
        "4. Remove candidates already in S; calculate rule-specific distances and their linear 10th percentile.",
        "5. Sample uniformly from candidates at or below max(minimum distance, 10th percentile); append to S.",
        "6. Recalculate compound and target topology metrics for S; retain the full replicate record.",
    ]: doc.add_paragraph(line)
    doc.add_heading("Mathematical note on FDI", 2)
    doc.add_paragraph("For node u supported by rᵤ of n herbs, pᵤ(k) = 1 − C(n − rᵤ, k)/C(n, k) is its retention probability after uniformly deleting k herbs. R(k) averages pᵤ(k) across the full-formula node union. FDI equals one minus the trapezoidal area under R(k) against k/n. If rᵤ = 1 for every node, R(k) = 1 − k/n and FDI = 0.5. Any cross-herb sharing increases retention and therefore lowers, rather than raises, FDI.")
    doc.add_heading("Empirical P values, FDR and convergence", 2)
    doc.add_paragraph("Two-sided empirical P values used plus-one upper and lower tails and were capped at 1. Benjamini-Hochberg adjustment was performed across the 15 target-FDI tests separately within each null. Interval membership remained descriptive. Convergence used the first 1,000, 5,000, 10,000 and 15,000 seeded replicates; no subset was redrawn.")
    doc.add_heading("Herb-label permutation", 2)
    doc.add_paragraph("Compound and target node endpoints were shuffled separately while retaining herb-specific edge counts and each global endpoint multiset. Duplicate endpoints assigned to one herb collapsed under the set-union metric, exactly as in the observed edge representation.")
    doc.add_heading("Computational implementation", 2)
    doc.add_paragraph("Integer bitsets provided exact union, intersection and support-count operations. The optimized implementation matched the set-based reference for every observed formula and node type within 1×10⁻¹². Full scripts, seeds, outputs and checksums are provided in the data archive.")

    table_specs = [
        ("Supplementary Table S1A | Formula identity and dosing", "The verified daily crude mass was 361 g.", old[0], 8.2),
        ("Supplementary Table S1B | Taxonomy and database mapping", "Identity and taxonomy remain separated to preserve readability.", old[1], 7.8),
        ("Supplementary Table S2 | Unified SQRCD EQF gate profile", "Categorical evidence states remain primary.", old[2], 8.2),
        ("Supplementary Table S3 | Target-evidence tier sensitivity", "Evidence quality and annotation discrimination are separate axes.", old[3], 7.4),
        ("Supplementary Table S4 | Disease-evidence source composition", "Disease annotation does not establish a formula response.", old[4], 8.0),
        ("Supplementary Table S5 | Complete subformula retention summary", "All 65,535 non-empty SQRCD subsets are represented.", old[5], 7.2),
        ("Supplementary Table S6 | Exact Shapley annotation contributions", "Values quantify marginal annotation coverage only.", old[6], 7.4),
        ("Supplementary Table S7 | Redundancy and concentration metrics", "Entropy and redundancy are reported as distinct properties.", old[7], 7.2),
        ("Supplementary Table S8 | Annotation edge-thinning summary", "Intervals are perturbation intervals, not biological confidence intervals.", old[8], 7.0),
        ("Supplementary Table S9 | Degree-preserving rewiring null", "This earlier concentration null is retained as a complementary topology audit.", old[9], 7.6),
        ("Supplementary Table S10 | GSE245885 quality-control summary", "The dataset remains low-confidence contextual evidence because design-level confounding is not identifiable.", old[10], 7.2),
        ("Supplementary Table S11 | GSE245885 leave-one-sample-out sensitivity", "Persistent separation does not remove the surgical-control limitation.", old[11], 7.4),
        ("Supplementary Table S12 | External formula identity audit", "Formula membership was locked independently of ETCM formula-level composition.", old[12], 7.3),
        ("Supplementary Table S13 | External benchmark exclusions", "Each exclusion is linked to the criterion that failed.", old[13], 8.0),
        ("Supplementary Table S14 | Cross-formula benchmark summary", "FDI has a non-redundant upper bound of 0.5.", old[14], 7.2),
        ("Supplementary Table S15 | Unified eight-domain state profiles", "Unavailable downstream evidence was not imputed.", old[16], 7.0),
        ("Supplementary Table S16 | Compound entity-harmonization sensitivity", "Identifier availability constrained structure-level harmonization.", old[17], 7.6),
        ("Supplementary Table S17 | Returned rater-workbook quality audit", "Identifying fields are not reproduced.", old[18], 7.5),
        ("Supplementary Table S18 | Overall field-level agreement", "Four-state results are primary; collapsed outputs are sensitivity analyses.", old[19], 7.8),
        ("Supplementary Table S19 | Domain-specific agreement", "Constant-category domains have non-estimable κ.", old[20], 7.5),
        ("Supplementary Table S20 | Formula-specific agreement", "Formula-level results expose the repeated structural boundary.", old[21], 7.6),
        ("Supplementary Table S21 | Leave-one-formula-out κ sensitivity", "The narrow range reflects repeated rating structure.", old[22], 7.6),
        ("Supplementary Table S22 | SQRCD rank within its size band", "Rank and denominator are reported together.", old[23], 8.0),
        ("Supplementary Table S23 | Inter-rater disagreement taxonomy", "No disagreement was hidden by post hoc adjudication.", old[24], 8.0),
        ("Supplementary Table S24 | Independent-assessor procedure record", "Organizer-reported and undocumented fields remain distinguished.", old[25], 7.8),
        ("Supplementary Table S25 | Stopped versus not estimable decision rules", "The clarified rule is prospective; observed ratings remain unchanged.", old[26], 8.0),
    ]
    for title_text, note, frame, size in table_specs: v9.add_table(doc, title_text, note, pretty_frame(frame), size)

    real = pd.read_csv(RESULTS / "v10_real_formula_summary_wide.csv")
    v9.add_table(doc, "Supplementary Table S26 | Real formula topology metrics", "Compound and target metrics use the harmonized cross-formula topology.", pretty_frame(real), 7.1)
    v9.add_table(doc, "Supplementary Table S27 | Herb-count-only target-FDI null", "Empirical P is two-sided; q is BH-FDR across 15 formulae.", pretty_frame(target_null_table("herb_count_only")), 7.5)
    v9.add_table(doc, "Supplementary Table S28 | Target-degree-matched target-FDI null", "The nearest-decile rule is specified in Supplementary Methods.", pretty_frame(target_null_table("target_degree")), 7.5)
    v9.add_table(doc, "Supplementary Table S29 | Joint target-plus-compound-degree target-FDI null", "Joint matching uses standardized log-degree Euclidean distance.", pretty_frame(target_null_table("target_plus_compound_degree")), 7.5)
    v9.add_table(doc, "Supplementary Table S30 | Herb-label permutation target-FDI null", "The permutation preserves herb edge counts and global endpoint multisets.", pretty_frame(target_null_table("herb_label_permutation")), 7.5)
    v9.add_table(doc, "Supplementary Table S31 | Null-replicate convergence", "Counts and SQRCD inference are shown at four seeded prefixes.", pretty_frame(convergence_table()), 7.8)
    correlations = pd.read_csv(RESULTS / "v10_conventional_metrics_vs_fdi.csv").rename(columns={"p_value": "nominal_p_exploratory"})
    v9.add_table(doc, "Supplementary Table S32 | Descriptive associations between conventional metrics and FDI", "Nominal P values are exploratory and do not support causal interpretation.", pretty_frame(correlations), 7.8)
    v9.add_table(doc, "Supplementary Table S33 | Pseudo-formula matching audit summary", "The complete herb-level audit is provided as CSV.", pretty_frame(matching_summary()), 7.4)

    figure_specs = [
        ("Supplementary Figure S1 | Compound entity harmonization", V9_FIG / "Supplementary_Figure_S3_compound_harmonization_V9.png", "Native identifiers and normalized names are compared; uniform structure identifiers were unavailable."),
        ("Supplementary Figure S2 | Unified domain-state portability", V9_FIG / "Supplementary_Figure_S5_domain_portability_V8.png", "All 15 formulae use the same eight-domain evidence-state vocabulary."),
        ("Supplementary Figure S3 | Domain-level inter-rater disagreement", V9_FIG / "Supplementary_Figure_S6_disagreement_domains_V9.png", "The structural stopped-versus-not-estimable boundary accounts for almost all disagreements."),
        ("Supplementary Figure S4 | Leave-one-formula-out κ sensitivity", V9_FIG / "Supplementary_Figure_S7_LOFO_kappa_V9.png", "Four-state and unavailable-state-collapsed analyses are shown on appropriate scales."),
        ("Supplementary Figure S5 | Degree-preserving rewiring null", V9_FIG / "Supplementary_Figure_S8_degree_null_V9.png", "Concentration metrics are compared with a degree-preserving null."),
        ("Supplementary Figure S6 | Structural decomposition of FDI", FIGURES / "Supplementary_Figure_structural_decomposition.png", "The near-deterministic redundancy relation is a metric-behaviour check, not independent validation."),
        ("Supplementary Figure S7 | EQF gate profile after counterfactual testing", FIGURES / "Figure6_eqf_gate_profile.png", "EQF is retained as the downstream claim-control layer rather than the primary finding."),
        ("Supplementary Figure S8 | Null-replicate convergence", FIGURES / "Supplementary_Figure_null_convergence.png", "Interval counts and SQRCD empirical P values stabilized by 5,000 replicates."),
    ]
    for title_text, image, caption in figure_specs: v9.add_figure(doc, title_text, image, caption, width=9.4)
    doc.add_heading("Supplementary Data Files", 1)
    doc.add_paragraph("SQRCD_counterfactual_benchmark_V13_data_and_code.zip contains all four complete 15,000-replicate null metric files, empirical summaries, the full matching audit, convergence outputs, baseline machine-readable data, figures, scripts, the de-identified paired rating matrix, the 50-item rubric, software information and checksums.")
    v9.clean_document(doc); v9.set_alt_texts(doc, [f"Supplementary scientific figure S{i}." for i in range(1, 9)])
    out = MANU / "SQRCD_EQF_V10_supplementary_information.docx"; doc.save(out); return out


def convert(docx: Path) -> Path:
    subprocess.run([str(SOFFICE), "--headless", "--convert-to", "pdf", "--outdir", str(docx.parent), str(docx)], check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    return docx.with_suffix(".pdf")


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""): digest.update(chunk)
    return digest.hexdigest()


def build_archive(main: Path, supplement: Path) -> Path:
    archive = MANU / "SQRCD_counterfactual_benchmark_V13_data_and_code.zip"
    script_paths = [
        PROJECT / "scripts_temp" / "run_v10_negative_control_fast.py",
        PROJECT / "scripts_temp" / "run_v10_negative_control_full.py",
        PROJECT / "scripts_temp" / "extend_v10_counterfactual_benchmark.py",
        PROJECT / "scripts_temp" / "regenerate_v10_figures.py",
        PROJECT / "scripts_temp" / "validate_v10_bitset_metrics.py",
        PROJECT / "scripts_temp" / "build_v10_manuscript_docs_revised.py",
    ]
    with zipfile.ZipFile(archive, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as output:
        for folder, prefix in [(DATA, "data"), (RESULTS, "results"), (FIGURES, "figures")]:
            for path in folder.rglob("*"):
                if path.is_file(): output.write(path, Path(prefix) / path.relative_to(folder))
        for path in script_paths:
            if path.exists(): output.write(path, Path("scripts") / path.name)
        for path in [V9_EQF / "deidentified_paired_750_rating_matrix.csv", V9_EQF / "EQF_50_item_rubric_v8.csv", V9 / "08_reproducibility" / "software_versions.json"]:
            if path.exists(): output.write(path, Path("reproducibility") / path.name)
        output.writestr("README.txt", "V13 counterfactual benchmark archive. See the manuscript and Supplementary Information for definitions. Full null metrics are gzip-compressed CSV files.\n")
    return archive


def clean_unicode_all(doc: Document) -> None:
    bad_chars = ("\u00ad", "\ufffe", "￾")
    settings = doc.settings.element
    for tag, value in (("autoHyphenation", "false"), ("doNotHyphenateCaps", "true")):
        node = settings.find(qn(f"w:{tag}"))
        if node is None:
            node = OxmlElement(f"w:{tag}")
            settings.append(node)
        node.set(qn("w:val"), value)

    paragraphs = list(doc.paragraphs)
    for table in doc.tables:
        for row in table.rows:
            for cell in row.cells:
                paragraphs.extend(cell.paragraphs)
    for section in doc.sections:
        paragraphs.extend(section.header.paragraphs)
        paragraphs.extend(section.footer.paragraphs)

    for paragraph in paragraphs:
        p_pr = paragraph._p.get_or_add_pPr()
        if p_pr.find(qn("w:suppressAutoHyphens")) is None:
            suppress = OxmlElement("w:suppressAutoHyphens")
            suppress.set(qn("w:val"), "true")
            p_pr.append(suppress)
        for run in paragraph.runs:
            # Only rewrite text-bearing runs that contain a forbidden character;
            # rewriting drawing runs would remove embedded figures.
            if any(ch in run.text for ch in bad_chars):
                run.text = run.text.replace("\u00ad", "").replace("\ufffe", "").replace("￾", "")


def build_main_v13() -> Path:
    key = key_results()
    nulls = pd.read_csv(RESULTS / "v10_target_fdi_all_nulls.csv")
    dual_sq = nulls[(nulls.null_name == "target_plus_compound_degree") & (nulls.formula_id == "F000")].iloc[0]
    perm_sq = nulls[(nulls.null_name == "herb_label_permutation") & (nulls.formula_id == "F000")].iloc[0]
    diagnostics = pd.read_csv(RESULTS / "v13_diagnostic_key_results.csv", index_col=0)["value"]

    doc = Document()
    style_main(doc)
    title = p(doc, TITLE, center=True)
    title.runs[0].bold = True
    title.runs[0].font.size = Pt(16)
    for line in ["", AUTHORS, "", AFFIL_A, AFFIL_B, "", CORR, "1 These authors contributed equally to this work.", ""]:
        p(doc, line, center=True)
    doc.add_page_break()

    h(doc, "Abstract")
    p(doc, (
        "Network robustness is often used to support formula-level mechanisms in annotation-based herbal pharmacology, but robustness does not establish that an observed formula is distinguishable from counterfactual alternatives. We tested this distinction using Shenqi Runchang Decoction (SQRCD) and 14 fixed-composition comparator formulae. The study combined complete enumeration of 65,535 non-empty SQRCD subformulae, an annotation-level Formula Discrimination Index (FDI), leave-one-herb-out (LOHO) retention, three increasingly constrained pseudo-formula nulls and herb-label permutation. Target FDI was lower than compound FDI in all 15 formulae despite a median LOHO target retention of 0.909. For each formula, 15,000 null instances were generated under herb-count-only, target-degree and joint target-plus-compound-degree matching; 14, 14 and 12 observed target-FDI values, respectively, remained within their empirical 95% intervals. Under the joint-degree null, SQRCD exceeded the interval (two-sided empirical P = 0.030) but not after Benjamini-Hochberg correction across 15 formulae (q = 0.150), whereas F007 and F020 remained significant. Nine formulae, including SQRCD, remained within the 15,000-replicate herb-label permutation interval. These counterfactuals show that much of the observed formula-level discrimination can be reproduced under topology-controlled alternatives, whereas a minority of FDR-stable annotation-level exceptions warrant independent investigation."
    ))
    p(doc, "Keywords: annotation topology; counterfactual benchmark; formula discrimination; herbal pharmacology; network robustness; pseudo-formula")

    h(doc, "Introduction")
    p(doc, "Network pharmacology has made multi-component herbal-formula analysis technically accessible. Methodological studies have nevertheless shown that target sets, hub genes, enrichment profiles and deletion robustness depend strongly on annotation coverage and database architecture [1-3]. Major traditional-medicine platforms expand the available chemical and target universe but do not by themselves establish formula specificity [4-8].")
    p(doc, "The distinction between robustness and discrimination is central. Robustness asks whether an output persists after perturbing an observed formula. Discrimination asks whether the observed formula separates from plausible alternatives after controlling for formula size and annotation topology. If robustness reflected formula-level specificity, observed formulae should separate from topology-controlled counterfactuals. If they do not, a coherent network can be reproduced without preserving the original composition.")
    p(doc, "SQRCD was used as the exhaustive case study, followed by 14 independently specified fixed-composition formulae. We combined a complete subset lattice, FDI, increasingly constrained pseudo-formula nulls, identity-disrupting label permutation and matching-balance diagnostics. An Evidence Qualification Framework (EQF) was retained only as the downstream claim-control layer. The analysis therefore tests annotation structure and claim eligibility; it does not estimate efficacy, herbal compatibility, exposure or target engagement.")
    add_figure(doc, "Figure1_counterfactual_workflow_V13.png", width=6.25, legend=V13_FIGURE_LEGENDS[1])

    h(doc, "Methods")
    h(doc, "Study design and interpretive boundary", 2)
    p(doc, "The inferential contrast was the observed formula versus counterfactual annotation networks. SQRCD supplied the 16-herb exhaustive case study. Fourteen comparator identities that passed composition and mapping gates supplied a cross-formula portability benchmark. This benchmark tests annotation-level structure across formulae and is not a clinical validation cohort.")

    h(doc, "Analytical universes", 2)
    p(doc, "Two annotation universes served distinct purposes. The disease-supported SQRCD universe intersected formula-linked targets with constipation-related disease evidence and was used for complete subformula enumeration, evidence-tier sensitivity and SQRCD-specific FDI. It contained 139 disease-supported targets and 2,657 provisional compounds. The harmonized cross-formula topology universe used a common Encyclopedia of Traditional Chinese Medicine (ETCM) v2.0-derived herb topology and was used exclusively for comparisons among the 15 formulae and all counterfactual nulls. In that universe SQRCD contained 132 target nodes and 2,172 compound nodes. FDI values from these universes answer different questions and are not directly interchangeable.")

    h(doc, "Formula identity and annotation reconstruction", 2)
    p(doc, "SQRCD identity, processing state, daily crude-drug mass and preparation instructions were locked before analysis. Comparator identities were established from a government formulary and HERB 2.0; ETCM v2.0 supplied harmonized herb-level topology without redefining formula membership [9-11]. Candidate compounds were reconciled across the Traditional Chinese Medicine Systems Pharmacology Database and Analysis Platform (TCMSP), SymMap and related records, with PubChem used where entity normalization was available [4-6,12]. Target provenance was stratified using experimental and curated resources including ChEMBL, BindingDB and Open Targets [13-15].")

    h(doc, "Complete subformula enumeration and Formula Discrimination Index", 2)
    p(doc, "All 65,535 non-empty subsets of the 16-herb SQRCD formula were enumerated. Conventional summaries included node and edge counts, bipartite density, mean and minimum LOHO retention, multi-herb node fraction and unique-node fraction. Exact Shapley values quantified average marginal annotation coverage across formula backgrounds [16]; they do not estimate therapeutic contribution.")
    p(doc, "Let F contain n herbs and let A(F) be the union of annotated nodes. For node u, rᵤ is the number of herbs supporting u. After uniformly removing k herbs, its retention probability is")
    add_equation(doc, "pᵤ(k) = 1 − C(n − rᵤ, k) / C(n, k), with the numerator defined as 0 when k > n − rᵤ.")
    p(doc, "The exact mean retention curve R(k) averages pᵤ(k) over A(F). FDI is one minus the trapezoidal area under R(k) against k/n. A non-redundant union has R(k)=1−k/n and FDI=0.5, the upper bound under this formulation. Cross-herb sharing increases retention and lowers FDI. FDI quantifies annotation-level discrimination, not efficacy.")
    add_equation(doc, "FDI = 1 − (1/n)[R(0)/2 + ∑ₖ₌₁ⁿ⁻¹ R(k) + R(n)/2].")

    h(doc, "Increasingly constrained pseudo-formula counterfactuals", 2)
    p(doc, "Three null families were generated independently for every observed formula, each with 15,000 replicates and the same herb count. Eligible replacements came from the global annotated herb universe; observed members were excluded, sampling was without repetition within a pseudo-formula, and reuse across replicates was permitted. Null 1 controlled herb count only. Null 2 matched absolute target-degree distance. Null 3 used Euclidean distance after separate standardization of log(1+target degree) and log(1+compound degree). For Nulls 2 and 3, observed herbs were processed in descending rule-specific degree order, and one replacement was sampled uniformly from candidates at or below the larger of the minimum distance and the linear 10th percentile of remaining distances. Seeds and complete candidate audits are provided in Supplementary Methods and machine-readable files.")

    h(doc, "Matching-balance diagnostics", 2)
    p(doc, "For every Null 2 and Null 3 replicate, target- and compound-degree balance was quantified by the standardized mean difference (SMD) between the observed and sampled herb-degree distributions, using the pooled within-set standard deviation. Formula-level summaries report the median absolute SMD, its 2.5th–97.5th percentile range and the proportion of replicates with absolute SMD below 0.1. These diagnostics evaluate implemented covariate balance rather than biological exchangeability.")

    h(doc, "Herb-label permutation, empirical inference and convergence", 2)
    p(doc, "The identity-disruption null permuted compound and target endpoints across herb labels while retaining each herb's edge count and the global endpoint multiset. Fifteen thousand seeded networks were evaluated across all formulae. For observed statistic T and B replicates, two-sided empirical P values used plus-one upper and lower tails [17]. Benjamini-Hochberg false discovery rate (BH-FDR) adjustment was prespecified separately for the 15 target-FDI tests within each null family [18]. A single BH adjustment across all 60 target-FDI tests was added as a conservative sensitivity analysis. Empirical 2.5th–97.5th percentile intervals were descriptive. Convergence was evaluated at 1,000, 5,000, 10,000 and 15,000 replicates.")

    h(doc, "Evidence qualification, software and provenance", 2)
    p(doc, "The EQF was applied after counterfactual testing. Two independently completed 750-item assessments used the same locked dossiers and four nominal process states; public Gene Expression Omnibus datasets were retained as disease context rather than formula-intervention evidence [19-24]. Exact set algebra used integer bitsets and matched the set-based implementation within 1×10⁻¹². Full null replicates, diagnostic outputs, scripts, seeds, environment information and checksums are included in the data archive; provenance follows Research Object Crate (RO-Crate) principles [25].")

    h(doc, "Results")
    h(doc, "Complete SQRCD subformulae revealed a robustness-discrimination mismatch", 2)
    p(doc, "Within the disease-supported SQRCD universe, target annotations decayed more slowly than provisional compound annotations across all 65,535 non-empty subformulae. Disease-supported target FDI was 0.352, whereas provisional compound FDI was 0.451. Among the 12,870 eight-herb subformulae, 16.8% retained at least 80% of full-formula target coverage. Thus high local and intermediate-scale retention did not translate into strong global composition discrimination.")
    add_figure(doc, "Figure2_complete_subformula_V13.png", width=6.35, legend=V13_FIGURE_LEGENDS[2])

    h(doc, "The mismatch generalized across 14 comparator formulae", 2)
    p(doc, f"In the harmonized topology universe, target FDI was lower than compound FDI in all 15 formulae. Median target FDI was {key['target_fdi_median']:.3f}, compared with median compound FDI {key['compound_fdi_median']:.3f}, while median mean LOHO target retention remained {key['target_mean_loho_retention_median']:.3f}. SQRCD harmonized-topology target FDI was {key['sqrcd_target_fdi']:.3f}, distinct from its disease-supported value of 0.352, and its mean LOHO target retention was {key['sqrcd_target_mean_loho_retention']:.3f}.")
    add_figure(doc, "Figure3_formula_discrimination_V13.png", width=6.45, legend=V13_FIGURE_LEGENDS[3])

    h(doc, "Counterfactual nulls reproduced most observed target-FDI values", 2)
    p(doc, "Under herb-count-only and target-degree matching, 14 of 15 observed target-FDI values lay within their formula-specific empirical 95% intervals. F020 exceeded the upper interval in both nulls and remained significant after correction (q = 0.008 and q = 0.022). Under joint target-plus-compound-degree matching, 12 of 15 remained within their intervals. SQRCD, F007 and F020 exceeded the upper limits; SQRCD had two-sided empirical P = 0.030 and q = 0.150, whereas F007 (q = 0.004) and F020 (q = 0.002) remained FDR-stable. The global 60-test sensitivity retained 8 tests across 5 formulae at q < 0.05 and did not alter the classification of SQRCD.")
    p(doc, f"Balance diagnostics exposed a trade-off. Across formulae, the median absolute compound-degree SMD decreased from {diagnostics['median_abs_compound_smd_target_null']:.3f} under target-degree matching to {diagnostics['median_abs_compound_smd_joint_null']:.3f} under joint matching, improving for {int(diagnostics['formulae_joint_improved_compound_balance_n'])}/15 formulae. Median absolute target-degree SMD increased from {diagnostics['median_abs_target_smd_target_null']:.3f} to {diagnostics['median_abs_target_smd_joint_null']:.3f} and improved for only {int(diagnostics['formulae_joint_improved_target_balance_n'])}/15. Joint matching therefore strengthened compound-degree control but did not uniformly improve overall degree balance.")
    add_figure(doc, "Figure4_counterfactual_nulls_V13.png", width=6.35, legend=V13_FIGURE_LEGENDS[4])

    h(doc, "Identity disruption separated topology-compatible networks from exceptions", 2)
    p(doc, f"Nine of 15 observed target-FDI values, including SQRCD (two-sided empirical P = {perm_sq.empirical_p_two_sided:.3f}; q = {perm_sq.bh_fdr:.3f}), remained within the herb-label permutation interval. F001, F002, F005, F012, F013 and F020 lay outside; five remained significant after correction, whereas F002 did not (q = 0.101). F020 was the only cross-null FDR-stable exception across all four null families. F007 was specific to the joint-degree null. These labels describe annotation architecture and do not establish pharmacological specificity.")
    p(doc, "Interval classifications were unchanged from 5,000 through 15,000 replicates for all four null families; the label-permutation count stabilized at nine by 5,000 replicates.")
    add_figure(doc, "Figure5_label_permutation_V13.png", width=6.25, legend=V13_FIGURE_LEGENDS[5])

    h(doc, "Evidence qualification restricted downstream interpretation", 2)
    p(doc, "Identity and topology modules remained usable, but preparation-matched chemistry, causal human evidence, a formula-specific perturbation signature and structural-pair eligibility were incomplete or not estimable. The paired assessment yielded 689/750 exact four-state agreements (91.9%; κ = 0.847). The structural domain had 0/60 exact agreements because stopped and not estimable were applied systematically differently; collapsing those states in a sensitivity analysis increased agreement to 749/750 without re-rating or adjudication.")

    h(doc, "Discussion")
    p(doc, "The principal finding is that robustness and discrimination are distinct properties of annotation networks. SQRCD and its comparators could retain most targets after deletion while remaining close to counterfactual formulae with similar topology. The counterfactual framework did not uniformly reject formula-level structure; it separated a majority of topology-compatible networks from a smaller set of annotation-level exceptions.")
    p(doc, "The increasingly constrained nulls clarify what was controlled. Formula-size and target-degree constraints each reproduced 14 of 15 observed values. Joint matching reduced that count to 12, but the balance analysis showed why this result requires caution: compound-degree balance improved substantially, whereas target-degree balance worsened for most formulae. In addition, the nearest-decile rule often narrowed the initial replacement pool to five or six candidates per observed herb; for SQRCD the minimum, median and maximum were all five. Narrower joint-null intervals may therefore reflect both improved compound covariate control and reduced counterfactual diversity.")
    p(doc, "Identity permutation addressed a complementary question by preserving annotation margins while breaking herb-node assignment. Compatibility of SQRCD and eight other formulae indicates that part of their discrimination pattern persists without the original identity mapping. Conversely, F020 remained significant across all four null families, and F007 under the joint-degree null, supporting independent cross-database and preparation-aware investigation. These are prioritization signals, not evidence of efficacy or mechanism.")
    p(doc, "FDI is a transparent summary of the full deletion curve but is intentionally narrow. Its 0.5 upper bound and its relationship with multi-herb support follow from the union-coverage formulation. It should be interpreted with the complete retention curve, counterfactual distributions, matching diagnostics and evidence provenance. Shapley values likewise quantify marginal annotation coverage rather than compatibility or therapeutic contribution.")
    p(doc, "The study remains limited by one related database ecosystem, a small fixed formula set, an implemented rather than population-sampled herb universe and matching rules that are explicit but not uniquely privileged. Literature frequency, disease-specific degree, source count, preparation chemistry and measured exposure were not jointly matched. The joint-null candidate-space restriction further limits exchangeability. Disease transcriptomes provide context rather than formula response. These limitations restrict the scope of biological inference; the reported comparisons are conditional on the implemented annotation universe and matching rules.")
    p(doc, "EQF therefore functions as a final claim-control layer. A stable network should enter mechanistic interpretation only if it discriminates the observed composition from suitable counterfactuals and also passes preparation, provenance, human-context and task-identifiability gates.")

    h(doc, "Conclusion")
    p(doc, "Across 15 fixed-composition formulae, network robustness did not imply annotation-level formula discrimination. Most observed target-FDI values were reproduced by increasingly constrained pseudo-formulae, and nine remained compatible after herb-label identity disruption. A minority of FDR-stable exceptions warrants independent investigation. Counterfactual discrimination followed by evidence qualification provides a reproducible framework for distinguishing topology-compatible annotation signals from claims that warrant further mechanistic evaluation.")

    h(doc, "References")
    for reference in REFERENCES:
        p(doc, reference)
    h(doc, "Acknowledgements")
    p(doc, "The authors acknowledge the public databases, source studies and software resources that made these secondary computational analyses possible.")
    h(doc, "Author contributions")
    p(doc, "Junyi Yang: Conceptualization, Data curation, Formal analysis, Funding acquisition, Investigation, Methodology, Project administration, Resources, Supervision, Visualization, Writing-original draft, Writing-review & editing. Xizhong Zhao: Conceptualization, Data curation, Formal analysis, Funding acquisition, Investigation, Methodology, Project administration, Resources, Supervision, Visualization, Writing-original draft, Writing-review & editing. Ping Tang: Data curation, Formal analysis, Writing-original draft. Ying Chen: Data curation, Formal analysis, Writing-original draft, Writing-review & editing. Qiang Zhao: Data curation, Supervision, Writing-original draft. Jin Kang: Data curation, Supervision, Writing-original draft. Hong Mao: Data curation, Formal analysis, Methodology, Project administration, Supervision, Writing-original draft, Writing-review & editing.")
    h(doc, "Funding")
    p(doc, "This work was supported by the National Project for Prominent Traditional Chinese Medicine Specialties, Sichuan Provincial Department of Science and Technology (2024YFFK0044), and the Fundamental Research Funds for Public Welfare Research Institutes of Sichuan Province (2025-4-850).")
    h(doc, "Data availability")
    p(doc, "All data underlying the findings are provided in the manuscript, Supplementary Information and the versioned Zenodo archive at https://doi.org/10.5281/zenodo.22103254. The archive contains complete counterfactual replicate metrics, matching-balance diagnostics, the global 60-test sensitivity analysis, cross-null classifications, figure-source data, scripts, seeds, environment information and checksums. Analysis code is also available from the project GitHub repository at https://github.com/Jeerryyoung/SQRCD_EQF. The time-stamped study registration is available through the Open Science Framework at https://osf.io/n6gjy/. Third-party records are redistributed only where permitted; source identifiers and processing code are provided for reconstruction.")
    h(doc, "Ethics declarations")
    h(doc, "Ethics approval", 2)
    p(doc, "No new ethics approval was required because this study used publicly available, de-identified transcriptomic, annotation and database-derived records only.")
    h(doc, "Consent to participate", 2)
    p(doc, "Not applicable. No new participants were recruited.")
    h(doc, "Consent for publication", 2)
    p(doc, "Not applicable. The manuscript contains no identifiable individual-level data, personal images or case details.")
    h(doc, "Competing interests", 2)
    p(doc, "The authors declare no competing interests.")
    v9.set_alt_texts(doc, [
        "Counterfactual workflow ending in evidence qualification and claim control.",
        "Complete SQRCD subset retention landscape and disease-supported FDI.",
        "Cross-formula FDI and leave-one-herb-out robustness comparison.",
        "Three increasingly constrained pseudo-formula null comparisons.",
        "Herb-label permutation null comparison with adjusted q values.",
    ])
    clean_unicode_all(doc)
    out = MANU / "SQRCD_counterfactual_benchmark_V13_main_manuscript.docx"
    doc.save(out)
    return out


def balance_table(node_type: str) -> pd.DataFrame:
    frame = pd.read_csv(RESULTS / "v13_matching_balance_summary.csv")
    columns = [
        "null_name", "formula_id", "formula_name_en", "replicates",
        f"median_abs_{node_type}_degree_smd",
        f"q025_abs_{node_type}_degree_smd",
        f"q975_abs_{node_type}_degree_smd",
        f"proportion_abs_{node_type}_degree_smd_lt_0_1",
    ]
    return frame[columns]


def exception_table() -> pd.DataFrame:
    source = pd.read_csv(RESULTS / "v13_cross_null_exception_stability.csv")
    rows = []
    for row in source.itertuples(index=False):
        result = {"formula_id": row.formula_id, "formula_name_en": row.formula_name_en}
        for prefix, label in [
            ("count", "count_null"),
            ("target_degree", "target_degree_null"),
            ("joint_degree", "joint_degree_null"),
            ("label_permutation", "label_permutation_null"),
        ]:
            state = "Out" if getattr(row, f"{prefix}_outside_95") else "In"
            result[label] = f"{state}; q={getattr(row, f'{prefix}_bh_fdr'):.3f}"
        result["interpretation"] = row.interpretation
        rows.append(result)
    return pd.DataFrame(rows)


def global_bh_table() -> pd.DataFrame:
    frame = pd.read_csv(RESULTS / "v13_global_60_test_bh_sensitivity.csv")
    return frame[[
        "null_name", "formula_id", "formula_name_en", "observed",
        "empirical_p_two_sided", "bh_fdr", "bh_fdr_global_60",
        "within_95", "fdr_stable_within_family", "fdr_stable_global_60",
    ]]


def build_supplement_v13() -> Path:
    source = Document(V9_SUPP)
    old = [v9.table_to_df(table) for table in source.tables]
    doc = Document()
    v9.configure_supplement(doc)
    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = title.add_run("Supplementary Information")
    run.bold = True
    run.font.size = Pt(18)
    subtitle = doc.add_paragraph()
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    subtitle.add_run(TITLE).bold = True
    doc.add_paragraph("The supplement is numbered sequentially by first appearance: counterfactual benchmark, baseline annotation characterization and evidence-qualification audits. Machine-readable long tables are included in the accompanying archive.")

    doc.add_heading("Supplementary Methods", 1)
    doc.add_heading("Analytical universes", 2)
    doc.add_paragraph("The disease-supported SQRCD universe contained 139 constipation-supported target genes and 2,657 provisional compounds and was used only for SQRCD complete-subformula and evidence-tier analyses. The harmonized cross-formula topology universe used common Encyclopedia of Traditional Chinese Medicine (ETCM) v2.0 herb-level edges and was used only for the 15-formula comparisons and counterfactual nulls. SQRCD target FDI was 0.352 in the disease-supported universe and 0.395 in the harmonized topology universe; these values are not interchangeable.")
    doc.add_heading("Counterfactual hierarchy and nearest-decile matching", 2)
    doc.add_paragraph("Each pseudo-formula retained the observed herb count. Observed members were excluded from the annotated replacement universe, and sampling was without replacement within a replicate. Null 1 sampled uniformly. Null 2 used absolute target-degree distance. Null 3 used Euclidean distance after separate standardization of log(1+target degree) and log(1+compound degree). At each matched draw, eligibility required a distance no greater than the larger of the minimum distance and the linear 10th percentile of remaining distances.")
    doc.add_heading("Matching-balance diagnostic", 2)
    doc.add_paragraph("For each Null 2 and Null 3 replicate, the standardized mean difference compared observed and sampled herb-degree distributions using the pooled within-set standard deviation. Absolute values summarize imbalance. Formula-level outputs report the median, 2.5th–97.5th percentile interval and the proportion below 0.1. The metric evaluates implemented degree balance, not exchangeability of biological effects.")
    doc.add_heading("Formula Discrimination Index", 2)
    doc.add_paragraph("For a formula with n herbs, R(k) is the exact mean fraction of full-formula nodes retained after uniformly deleting k herbs. Formula Discrimination Index (FDI) was computed by trapezoidal integration on the equally spaced deletion fractions k/n:")
    equation = doc.add_paragraph("FDI = 1 − (1/n)[R(0)/2 + ∑ₖ₌₁ⁿ⁻¹ R(k) + R(n)/2].")
    equation.alignment = WD_ALIGN_PARAGRAPH.CENTER
    doc.add_paragraph("The non-redundant upper bound is 0.5 under this union-coverage formulation. FDI measures annotation loss under composition change and is not a measure of efficacy or therapeutic specificity.")
    doc.add_heading("Empirical inference and convergence", 2)
    doc.add_paragraph("Two-sided empirical P values used plus-one upper and lower tails and were capped at 1. Benjamini-Hochberg (BH) adjustment was prespecified across the 15 target-FDI tests separately within each null family because the four nulls represent distinct counterfactual hypotheses. A global BH adjustment across all 60 target-FDI tests was additionally reported as a conservative sensitivity analysis. Convergence used fixed prefixes of the same seeded replicate streams; no replicate subset was redrawn.")

    doc.add_heading("Supplementary Part I | Counterfactual benchmark", 1)
    v9.add_table(doc, "Supplementary Table S1 | Herb-count-only target-FDI null", "Two-sided empirical P values and BH-adjusted q values are reported across 15 formulae.", pretty_frame(target_null_table("herb_count_only")), 7.5)
    v9.add_table(doc, "Supplementary Table S2 | Target-degree-matched target-FDI null", "The nearest-decile rule is defined in Supplementary Methods.", pretty_frame(target_null_table("target_degree")), 7.5)
    v9.add_table(doc, "Supplementary Table S3 | Joint target-plus-compound-degree target-FDI null", "Joint matching constrained two degree dimensions but narrowed the replacement set.", pretty_frame(target_null_table("target_plus_compound_degree")), 7.5)
    v9.add_table(doc, "Supplementary Table S4 | Herb-label permutation target-FDI null", "The permutation preserved herb edge counts and global endpoint multisets.", pretty_frame(target_null_table("herb_label_permutation")), 7.5)
    v9.add_table(doc, "Supplementary Table S5 | Null-replicate convergence", "Counts and SQRCD inference are shown at four fixed replicate prefixes.", pretty_frame(convergence_table()), 7.8)
    correlations = pd.read_csv(RESULTS / "v10_conventional_metrics_vs_fdi.csv").rename(columns={"p_value": "nominal_p_exploratory"})
    v9.add_table(doc, "Supplementary Table S6 | Descriptive associations between conventional metrics and FDI", "Nominal P values are exploratory metric checks.", pretty_frame(correlations), 7.8)
    v9.add_table(doc, "Supplementary Table S7 | Pseudo-formula candidate-space audit", "The complete herb-level audit is supplied as CSV; several joint-degree pools contained only five or six initially eligible candidates.", pretty_frame(matching_summary()), 7.3)
    v9.add_table(doc, "Supplementary Table S8A | Target-degree balance diagnostics", "Median, 2.5th–97.5th percentile interval and proportion with |SMD| < 0.1 are shown for 15,000 replicates per formula and null.", pretty_frame(balance_table("target")), 7.1)
    v9.add_table(doc, "Supplementary Table S8B | Compound-degree balance diagnostics", "Median, 2.5th–97.5th percentile interval and proportion with |SMD| < 0.1 are shown for 15,000 replicates per formula and null.", pretty_frame(balance_table("compound")), 7.1)
    v9.add_table(doc, "Supplementary Table S9 | Cross-null exception stability", "Statuses are annotation-level only. In/Out denotes empirical 95% interval membership; q is BH-adjusted within each 15-formula null family.", pretty_frame(exception_table()), 6.9)
    v9.add_table(doc, "Supplementary Table S10 | Global 60-test BH sensitivity", "Per-null-family correction is primary; this table applies one conservative BH adjustment to all 60 target-FDI tests.", pretty_frame(global_bh_table()), 7.0)
    add_supplementary_figure(doc, "Supplementary Figure S1 | Matching-balance diagnostics", FIGURES / "Supplementary_Figure_matching_balance_V13.png", "Dashed lines mark |SMD| = 0.1. Joint matching improved compound-degree balance for most formulae but did not uniformly improve target-degree balance.", width=9.5)
    add_supplementary_figure(doc, "Supplementary Figure S2 | Null-replicate convergence", FIGURES / "Supplementary_Figure_null_convergence.png", "Interval counts and SQRCD empirical P values stabilized by 5,000 replicates.", width=9.4)

    doc.add_heading("Supplementary Part II | Baseline annotation characterization", 1)
    baseline_specs = [
        ("Supplementary Table S11A | Formula identity and dosing", "The verified daily crude mass was 361 g.", old[0], 8.2),
        ("Supplementary Table S11B | Taxonomy and database mapping", "Identity and taxonomy are separated for readability.", old[1], 7.8),
        ("Supplementary Table S12 | Target-evidence tier sensitivity within the SQRCD disease-supported network", "These FDI values belong to the disease-supported SQRCD universe and are not cross-formula values.", old[3], 7.4),
        ("Supplementary Table S13 | Disease-evidence source composition", "Disease annotation does not establish a formula response.", old[4], 8.0),
        ("Supplementary Table S14 | Complete SQRCD subformula retention summary", "All 65,535 non-empty subsets are represented.", old[5], 7.2),
        ("Supplementary Table S15 | Exact Shapley annotation contributions", "Values quantify marginal annotation coverage only.", old[6], 7.4),
        ("Supplementary Table S16 | Redundancy and concentration metrics", "Entropy and redundancy are distinct properties.", old[7], 7.2),
        ("Supplementary Table S17 | Annotation edge-thinning summary", "Intervals are perturbation intervals, not biological confidence intervals.", old[8], 7.0),
        ("Supplementary Table S18 | Degree-preserving rewiring null", "This concentration null is complementary to the formula-level counterfactuals.", old[9], 7.6),
        ("Supplementary Table S19 | Comparator formula identity audit", "Membership was locked independently of ETCM formula-level composition.", old[12], 7.3),
        ("Supplementary Table S20 | Comparator exclusions", "Each exclusion is linked to the criterion that failed.", old[13], 8.0),
        ("Supplementary Table S21 | Cross-formula FDI in the harmonized topology universe", "These values use the common cross-formula topology and are not interchangeable with disease-supported SQRCD FDI.", old[14], 7.2),
        ("Supplementary Table S22 | Compound entity-harmonization sensitivity", "Identifier availability constrained structure-level harmonization.", old[17], 7.6),
        ("Supplementary Table S23 | Real formula topology metrics", "Compound and target metrics use the harmonized cross-formula topology.", pd.read_csv(RESULTS / "v10_real_formula_summary_wide.csv"), 7.1),
    ]
    for title_text, note, frame, size in baseline_specs:
        v9.add_table(doc, title_text, note, pretty_frame(frame), size)
    add_supplementary_figure(doc, "Supplementary Figure S3 | Compound entity harmonization", V9_FIG / "Supplementary_Figure_S3_compound_harmonization_V9.png", "Native identifiers and normalized names are compared; uniform structure identifiers were unavailable.", width=9.2)
    add_supplementary_figure(doc, "Supplementary Figure S4 | Network size versus target FDI", FIGURES / "Supplementary_Figure_network_size_V13.png", "The association is descriptive and is not used as an independent biological result.", width=7.4)
    add_supplementary_figure(doc, "Supplementary Figure S5 | Crude-mass-weighted sensitivity", FIGURES / "Supplementary_Figure_crude_mass_V13.png", "Retained crude-mass fraction is an annotation sensitivity variable and does not represent exposure.", width=8.2)
    add_supplementary_figure(doc, "Supplementary Figure S6 | Structural decomposition of FDI", FIGURES / "Supplementary_Figure_structural_decomposition.png", "The redundancy relation is a metric-behaviour check, not independent validation.", width=9.0)
    add_supplementary_figure(doc, "Supplementary Figure S7 | Degree-preserving rewiring null", V9_FIG / "Supplementary_Figure_S8_degree_null_V9.png", "Concentration metrics are compared with a degree-preserving null.", width=9.0)

    doc.add_heading("Supplementary Part III | Evidence-qualification audits", 1)
    audit_specs = [
        ("Supplementary Table S24 | Unified SQRCD EQF gate profile", "Categorical evidence states remain primary.", old[2], 8.2),
        ("Supplementary Table S25 | GSE245885 quality-control summary", "The dataset remains low-confidence contextual evidence because design-level confounding is not identifiable.", old[10], 7.2),
        ("Supplementary Table S26 | GSE245885 leave-one-sample-out sensitivity", "Persistent separation does not remove the surgical-control limitation.", old[11], 7.4),
        ("Supplementary Table S27 | Unified eight-domain state profiles", "Unavailable downstream evidence was not imputed.", old[16], 7.0),
        ("Supplementary Table S28 | Returned rater-workbook quality audit", "Identifying fields are not reproduced.", old[18], 7.5),
        ("Supplementary Table S29 | Overall field-level agreement", "Four-state results are primary; collapsed outputs are sensitivity analyses.", old[19], 7.8),
        ("Supplementary Table S30 | Domain-specific agreement", "Constant-category domains have non-estimable κ.", old[20], 7.5),
        ("Supplementary Table S31 | Formula-specific agreement", "Formula-level results expose the repeated structural-state boundary.", old[21], 7.6),
        ("Supplementary Table S32 | Leave-one-formula-out κ sensitivity", "The narrow range reflects repeated rating structure.", old[22], 7.6),
        ("Supplementary Table S33 | SQRCD rank within its size band", "Rank and denominator are reported together.", old[23], 8.0),
        ("Supplementary Table S34 | Inter-rater disagreement taxonomy", "No disagreement was hidden by post hoc adjudication.", old[24], 8.0),
        ("Supplementary Table S35 | Independent-assessor procedure record", "Organizer-reported and undocumented fields remain distinguished.", old[25], 7.8),
        ("Supplementary Table S36 | Stopped versus not estimable decision rules", "The clarified rule is prospective; observed ratings remain unchanged.", old[26], 8.0),
    ]
    for title_text, note, frame, size in audit_specs:
        v9.add_table(doc, title_text, note, pretty_frame(frame), size)
    add_supplementary_figure(doc, "Supplementary Figure S8 | Unified domain-state portability", V9_FIG / "Supplementary_Figure_S5_domain_portability_V8.png", "All formulae use the same eight-domain vocabulary.", width=9.45)
    add_supplementary_figure(doc, "Supplementary Figure S9 | Domain-level inter-rater disagreement", V9_FIG / "Supplementary_Figure_S6_disagreement_domains_V9.png", "The stopped-versus-not-estimable boundary accounts for almost all disagreements.", width=9.45)
    add_supplementary_figure(doc, "Supplementary Figure S10 | Leave-one-formula-out κ sensitivity", V9_FIG / "Supplementary_Figure_S7_LOFO_kappa_V9.png", "Four-state and unavailable-state-collapsed results are shown on appropriate scales.", width=8.75, force_page_break=False)
    add_supplementary_figure(doc, "Supplementary Figure S11 | EQF gate profile after counterfactual testing", FIGURES / "Figure6_eqf_gate_profile.png", "EQF is the downstream claim-control layer rather than the primary result.", width=9.45)
    doc.add_heading("Supplementary Data Files", 1)
    doc.add_paragraph("SQRCD_counterfactual_benchmark_V13_data_and_code.zip contains complete 15,000-replicate null metrics, matching-balance replicates and summaries, the global 60-test BH sensitivity, cross-null exception classifications, the full matching audit, baseline data, figures, scripts, de-identified paired ratings, the 50-item rubric, software information and checksums.")
    v9.set_alt_texts(doc, [f"Supplementary scientific figure S{i}." for i in range(1, 12)])
    clean_unicode_all(doc)
    out = MANU / "SQRCD_counterfactual_benchmark_V13_supplementary_information.docx"
    doc.save(out)
    return out


def build_archive_v13() -> Path:
    archive = MANU / "SQRCD_counterfactual_benchmark_V13_data_and_code.zip"
    script_paths = [
        PROJECT / "scripts_temp" / "extend_v10_counterfactual_benchmark.py",
        PROJECT / "scripts_temp" / "validate_v10_bitset_metrics.py",
        PROJECT / "scripts_temp" / "build_v13_submission_lock.py",
        PROJECT / "scripts_temp" / "build_v13_submission_materials.py",
        PROJECT / "scripts_temp" / "make_v13_contact_sheets.py",
        PROJECT / "scripts_temp" / "regenerate_v13_figures.py",
    ]
    with zipfile.ZipFile(archive, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as output:
        for folder, prefix in [(DATA, "data"), (RESULTS, "results"), (FIGURES, "figures")]:
            for path in folder.rglob("*"):
                if path.is_file():
                    output.write(path, Path(prefix) / path.relative_to(folder))
        for path in script_paths:
            if path.exists():
                output.write(path, Path("scripts") / path.name)
        for path in [V9_EQF / "deidentified_paired_750_rating_matrix.csv", V9_EQF / "EQF_50_item_rubric_v8.csv", V9 / "08_reproducibility" / "software_versions.json"]:
            if path.exists():
                output.write(path, Path("reproducibility") / path.name)
        output.writestr("README.txt", "Journal-neutral V13 submission-lock counterfactual benchmark archive. Full null metrics and matching-balance replicate diagnostics are gzip-compressed CSV files. Per-family and global 60-test BH results are included. No journal acceptance or publication status is implied.\n")
    return archive


def main():
    MANU.mkdir(parents=True, exist_ok=True)
    main_doc = build_main_v13()
    supplement_doc = build_supplement_v13()
    main_pdf = convert(main_doc)
    supplement_pdf = convert(supplement_doc)
    archive = build_archive_v13()
    delivered = [main_doc, supplement_doc, main_pdf, supplement_pdf, archive]
    manifest = MANU / "V13_delivery_manifest.sha256"
    manifest.write_text("\n".join(f"{sha256(path)}  {path.name}" for path in delivered) + "\n", encoding="utf-8")
    words = len("\n".join(paragraph.text for paragraph in Document(main_doc).paragraphs).split())
    (MANU / "V13_build_summary.txt").write_text(
        f"Title: {TITLE}\nMain words: {words}\nReferences: {len(REFERENCES)}\nMain figures: 5\nSupplementary tables: 36 numbered entries plus two split tables\nSupplementary figures: 11\nNull replicates per family: 15000\nGlobal BH sensitivity tests: 60\n",
        encoding="utf-8",
    )
    print(main_doc)
    print(supplement_doc)
    print(main_pdf)
    print(supplement_pdf)
    print(archive)
    print("words", words)


if __name__ == "__main__":
    main()
