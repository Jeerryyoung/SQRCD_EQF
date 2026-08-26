"""Build journal-neutral V13 submission and repository-update materials."""

from __future__ import annotations

import csv
import hashlib
import json
import os
import shutil
import subprocess
import zipfile
from datetime import date
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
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
MANU = V13 / "07_manuscript"
SUBMISSION = V13 / "08_submission"
REPOSITORY = V13 / "09_repository_update"
SOFFICE = Path(
    os.environ.get(
        "LIBREOFFICE_PATH",
        shutil.which("soffice") or r"C:\Program Files\LibreOffice\program\soffice.exe",
    )
)

TITLE = "Network robustness does not imply formula discrimination in annotation-based herbal pharmacology"
AUTHORS = "Junyi Yang; Xizhong Zhao; Ping Tang; Ying Chen; Qiang Zhao; Jin Kang; Hong Mao"
GITHUB = "https://github.com/Jeerryyoung/SQRCD_EQF"
BASELINE_DOI = "https://doi.org/10.5281/zenodo.22031358"
ZENODO_DRAFT = "https://zenodo.org/uploads/22103254"
RESERVED_DOI = "https://doi.org/10.5281/zenodo.22103254"
OSF = "https://osf.io/n6gjy/"


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def configure(doc: Document) -> None:
    style = doc.styles["Normal"]
    style.font.name = "Times New Roman"
    style.font.size = Pt(11)
    style.paragraph_format.line_spacing = 1.15
    style.paragraph_format.space_after = Pt(6)
    for section in doc.sections:
        section.top_margin = Inches(0.85)
        section.bottom_margin = Inches(0.85)
        section.left_margin = Inches(0.9)
        section.right_margin = Inches(0.9)


def heading(doc: Document, text: str, level: int = 1):
    paragraph = doc.add_paragraph()
    run = paragraph.add_run(text)
    run.bold = True
    run.font.size = Pt(14 if level == 1 else 12)
    return paragraph


def bullet(doc: Document, text: str) -> None:
    doc.add_paragraph(text, style="List Bullet")


def convert(path: Path) -> Path:
    subprocess.run(
        [str(SOFFICE), "--headless", "--convert-to", "pdf", "--outdir", str(path.parent), str(path)],
        check=True,
        capture_output=True,
    )
    return path.with_suffix(".pdf")


def build_cover_letter() -> tuple[Path, Path]:
    doc = Document()
    configure(doc)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p.add_run(date.today().strftime("%d %B %Y"))
    doc.add_paragraph("Dear Editor,")
    doc.add_paragraph(
        f"Please consider our manuscript, \"{TITLE},\" for publication in [Journal name]."
    )
    doc.add_paragraph(
        "This computational methods study addresses a recurring inferential problem in annotation-based herbal pharmacology: deletion robustness is frequently treated as evidence that a formula is compositionally distinctive. We separate these questions by comparing observed formula networks with explicit counterfactual alternatives."
    )
    doc.add_paragraph("The principal contributions are:")
    bullet(doc, "complete enumeration of all 65,535 non-empty subformulae of a 16-herb case formula;")
    bullet(doc, "an annotation-level Formula Discrimination Index evaluated alongside deletion robustness;")
    bullet(doc, "15,000-replicate herb-count, target-degree, joint target-plus-compound-degree and herb-label-permutation benchmarks across 15 fixed-composition formulae;")
    bullet(doc, "replicate-level matching-balance diagnostics and false-discovery-rate-controlled exception classification; and")
    bullet(doc, "a downstream evidence-qualification layer that prevents topology-compatible results from being promoted to therapeutic mechanisms.")
    doc.add_paragraph(
        "Most observed target-discrimination values were reproduced by topology-controlled alternatives. A small number of annotation-level exceptions remained, with one formula stable across all four null families. The study does not claim clinical efficacy, herbal compatibility, exposure, target engagement or a validated therapeutic mechanism."
    )
    doc.add_paragraph(
        "The manuscript is original, is not under consideration elsewhere, and has been approved by all authors. No new participants were recruited and only public, de-identified data were analysed. The authors declare no competing interests. Data, complete counterfactual outputs, scripts, seeds and checksums are supplied in the accompanying archive; a journal-neutral baseline release is available through Zenodo and the public project repository."
    )
    doc.add_paragraph("Thank you for considering this work.")
    doc.add_paragraph("Sincerely,")
    doc.add_paragraph(
        "Junyi Yang, corresponding author\nDepartment of Anorectal Surgery\nThe Sichuan First Hospital of Traditional Chinese Medicine\nChengdu 610031, China\nyangjunyi@sc2zyy.com\nORCID: 0000-0001-7145-1122"
    )
    path = SUBMISSION / "SQRCD_V13_journal_neutral_cover_letter.docx"
    doc.save(path)
    return path, convert(path)


def build_guide() -> tuple[Path, Path]:
    doc = Document()
    configure(doc)
    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = title.add_run("V13投稿与公开仓库更新指南")
    run.bold = True
    run.font.size = Pt(18)
    doc.add_paragraph(
        "本指南用于把V13整理为期刊中性的最终锁定候选版本。它不表示任何期刊已经接收稿件，也不表示新的Zenodo版本已经发布。"
    )
    heading(doc, "1. 投稿核心文件")
    for text in [
        "Main_Manuscript.docx / Main_Manuscript.pdf：主文，含首页、行号、页码、正文声明和图例。",
        "Supplementary_Information.docx / Supplementary_Information.pdf：按首次出现顺序编号至S36（含S8A/S8B和S11A/S11B）及11幅补充图。",
        "SQRCD_counterfactual_benchmark_V13_data_and_code.zip：完整15,000次反事实重复、匹配平衡、全局60项BH敏感性、脚本、种子、评分矩阵和校验信息。",
        "SQRCD_V13_journal_neutral_cover_letter.docx / .pdf：需把[Journal name]替换为目标期刊。",
    ]:
        bullet(doc, text)
    heading(doc, "2. 投稿前必须完成的DOI动作")
    doc.add_paragraph(
        f"当前公开基线记录为 {BASELINE_DOI}；V13草稿为 {ZENODO_DRAFT}，预留DOI为 {RESERVED_DOI}。V13归档应上传至该草稿并保持draft。只有在本地、GitHub和Zenodo文件哈希一致、数据可公开且准备正式投稿时才发布。"
    )
    bullet(doc, "不要把基线DOI描述成已经包含V13最终锁定资料，也不要把预留DOI描述成已公开可访问。")
    bullet(doc, "不要在Zenodo标题或描述中写任何期刊名称、accepted或published。")
    bullet(doc, "发布前核对文件大小、SHA-256、作者、许可证、关键词、版本号和Related identifiers。")
    heading(doc, "3. 建议的Zenodo元数据")
    doc.add_paragraph("Resource type: Dataset / Software; version: 13.0.0; access while checking: Draft; intended access after final lock: Open; licence: CC BY 4.0 for data/documents and repository LICENSE for code. Suggested title: SQRCD counterfactual formula-discrimination benchmark: data, code and reproducibility materials.")
    heading(doc, "4. GitHub更新")
    doc.add_paragraph(f"Repository: {GITHUB}")
    for text in [
        "新建独立分支v13-submission-lock；暂不合并main，暂不发布release；",
        "更新README，使反事实benchmark成为首要贡献，EQF为downstream claim-control layer；",
        "提交results、figure-source data、scripts、environment、checksums、RELEASE_NOTES_V13.md和ZENODO_METADATA_V13.json；",
        "不要提交评估者姓名、签名、日期、自由文本备注或受许可证限制的原始数据库导出；",
        "Zenodo新版本发布后，在README和CITATION.cff中加入version-specific DOI。",
    ]:
        bullet(doc, text)
    heading(doc, "5. OSF")
    doc.add_paragraph(
        f"OSF时间戳登记入口为 {OSF}。已冻结的registration不应为适应期刊而修改。普通项目页可增加一条journal-neutral更新，指向GitHub release和Zenodo新版本。"
    )
    heading(doc, "6. 投稿前最终检查")
    for text in [
        "在目标期刊名确定后更新Cover Letter。",
        "确认新Zenodo DOI可匿名下载，再替换主文Data availability。",
        "核对摘要、正文、图注中所有缩写首次出现均有全称。",
        "确认主文5幅图、补充材料11幅图均清晰，无裁切和乱码。",
        "核对第三方数据许可，不重复发布受限原始导出。",
        "重新生成并核对submission_manifest.csv与SHA256SUMS.txt。",
    ]:
        bullet(doc, text)
    path = SUBMISSION / "SQRCD_V13_submission_and_repository_update_guide.docx"
    doc.save(path)
    return path, convert(path)


def write_text_materials() -> None:
    readme = f"""# SQRCD counterfactual formula-discrimination benchmark

This journal-neutral repository contains data, code and reproducibility materials for the manuscript **{TITLE}**.

## Scope

The project separates deletion robustness from annotation-level formula discrimination using complete subformula enumeration, the Formula Discrimination Index, three increasingly constrained pseudo-formula null families, herb-label permutation and downstream evidence qualification.

## Interpretation boundary

Outputs describe annotation topology. They do not estimate clinical efficacy, herbal compatibility, exposure, target engagement or a validated therapeutic mechanism.

## Public records

- GitHub: {GITHUB}
- Baseline Zenodo release: {BASELINE_DOI}
- Time-stamped OSF registration: {OSF}

The V13 archive should be saved to the journal-neutral Zenodo draft at {ZENODO_DRAFT}. Publication should occur only after file hashes, repository state and manuscript availability wording are final.
"""
    (REPOSITORY / "README.md").write_text(readme, encoding="utf-8")
    release = """# V13 release notes

## Added

- 15,000-replicate herb-count-only pseudo-formula benchmark for each of 15 formulae.
- 15,000-replicate target-degree-matched benchmark.
- 15,000-replicate joint target-plus-compound-degree benchmark.
- 15,000-replicate herb-label-permutation benchmark.
- Replicate-level target- and compound-degree balance diagnostics.
- Proportions of matching replicates with absolute standardized mean difference below 0.1.
- Conservative global Benjamini-Hochberg sensitivity across all 60 target-FDI tests.
- Cross-null exception-stability classification and convergence checks.
- Sequential Supplementary Information numbering with split target- and compound-degree balance tables.

## Interpretation

Most observed target-FDI values were compatible with topology-controlled alternatives. F020 was the only false-discovery-rate-stable exception across all four null families. SQRCD showed a nominal joint-null deviation that did not survive correction across formulae.

## Breaking conceptual change

The counterfactual benchmark is the primary contribution. The Evidence Qualification Framework remains a downstream claim-control layer.
"""
    (REPOSITORY / "RELEASE_NOTES_V13.md").write_text(release, encoding="utf-8")
    checklist = f"""# GitHub update checklist

- [ ] Create and push branch `v13-submission-lock`; do not merge or publish a release yet.
- [ ] Upload journal-neutral README and release notes.
- [ ] Add V13 scripts, processed outputs, figure-source data and checksums.
- [ ] Exclude assessor identities and licence-restricted raw exports.
- [ ] Run repository tests and verify deterministic key outputs.
- [ ] Save the new Zenodo version as a draft and verify uploaded file hashes.
- [ ] Publish only immediately before submission after all three records agree.
- [ ] Add the confirmed version-specific DOI to README and CITATION.cff after publication.
- [ ] Verify public anonymous access at {GITHUB}.
"""
    (REPOSITORY / "GITHUB_UPDATE_CHECKLIST.md").write_text(checklist, encoding="utf-8")
    availability = f"""DATA AVAILABILITY FINALIZATION

Current baseline DOI: {BASELINE_DOI}
V13 Zenodo draft: {ZENODO_DRAFT}
Reserved DOI (not public until the draft is published): {RESERVED_DOI}
GitHub: {GITHUB}
OSF registration: {OSF}

Before submission:
1. Upload the V13 archive to the journal-neutral Zenodo draft and save without publishing.
2. Confirm the uploaded filename and local SHA-256 before publication.
3. Publish only after the target journal is selected and the manuscript is otherwise locked.
4. Confirm that the version-specific DOI is publicly resolvable before submitting a manuscript that cites it as the final archive.

Suggested final statement after DOI confirmation:
All data underlying the findings are provided in the manuscript, Supplementary Information and the versioned Zenodo archive at {RESERVED_DOI}. The archive contains complete counterfactual replicate metrics, matching-balance diagnostics, the global 60-test sensitivity analysis, cross-null classifications, figure-source data, scripts, seeds, environment information and checksums. Analysis code is also available at {GITHUB}. The time-stamped study registration is available at {OSF}. Third-party records are redistributed only where permitted; source identifiers and processing code are provided for reconstruction.
"""
    (SUBMISSION / "DATA_AVAILABILITY_FINALIZATION.txt").write_text(availability, encoding="utf-8")
    highlights = """Highlights

- Network robustness and formula discrimination were tested as distinct properties.
- Four 15,000-replicate counterfactual families benchmarked 15 formulae.
- Most observed target-FDI values were reproduced by topology-controlled alternatives.
- One cross-null FDR-stable exception remained; SQRCD did not survive correction.
- Evidence qualification constrained topology findings before mechanistic interpretation.
"""
    (SUBMISSION / "HIGHLIGHTS.txt").write_text(highlights, encoding="utf-8")
    title_page = f"""{TITLE}

Authors
{AUTHORS}

Affiliations
a Department of Anorectal Surgery, The Sichuan First Hospital of Traditional Chinese Medicine, Chengdu, 610031, China
b Department of Anorectal Surgery, Institute of Traditional Chinese Medicine, Sichuan Academy of Chinese Medicine, Chengdu, 610031, China

Corresponding author
Junyi Yang; yangjunyi@sc2zyy.com; ORCID 0000-0001-7145-1122
"""
    (SUBMISSION / "TITLE_PAGE.txt").write_text(title_page, encoding="utf-8")
    metadata = {
        "metadata": {
            "title": "SQRCD counterfactual formula-discrimination benchmark: data, code and reproducibility materials",
            "upload_type": "dataset",
            "description": "Journal-neutral data, code and reproducibility archive supporting a counterfactual benchmark of annotation-level formula discrimination. The archive does not indicate acceptance or publication by any journal.",
            "creators": [
                {"name": "Yang, Junyi", "orcid": "0000-0001-7145-1122", "affiliation": "The Sichuan First Hospital of Traditional Chinese Medicine"},
                {"name": "Zhao, Xizhong"}, {"name": "Tang, Ping"}, {"name": "Chen, Ying"},
                {"name": "Zhao, Qiang"}, {"name": "Kang, Jin"}, {"name": "Mao, Hong"},
            ],
            "version": "13.0.0",
            "keywords": ["counterfactual benchmark", "formula discrimination", "annotation topology", "network robustness", "herbal pharmacology"],
            "license": "cc-by-4.0",
            "related_identifiers": [
                {"identifier": GITHUB, "relation": "isSupplementTo", "scheme": "url"},
                {"identifier": OSF, "relation": "isSupplementTo", "scheme": "url"},
            ],
            "notes": "Create as a new version of the existing journal-neutral Zenodo concept record. Replace neither the concept DOI nor the version-specific DOI until publication is visibly confirmed.",
        }
    }
    (REPOSITORY / "ZENODO_METADATA_V13.json").write_text(json.dumps(metadata, ensure_ascii=False, indent=2), encoding="utf-8")


def copy_submission_files() -> list[Path]:
    mapping = {
        MANU / "SQRCD_counterfactual_benchmark_V13_main_manuscript.docx": SUBMISSION / "Main_Manuscript.docx",
        MANU / "SQRCD_counterfactual_benchmark_V13_main_manuscript.pdf": SUBMISSION / "Main_Manuscript.pdf",
        MANU / "SQRCD_counterfactual_benchmark_V13_supplementary_information.docx": SUBMISSION / "Supplementary_Information.docx",
        MANU / "SQRCD_counterfactual_benchmark_V13_supplementary_information.pdf": SUBMISSION / "Supplementary_Information.pdf",
        MANU / "SQRCD_counterfactual_benchmark_V13_data_and_code.zip": SUBMISSION / "SQRCD_counterfactual_benchmark_V13_data_and_code.zip",
    }
    for source, target in mapping.items():
        shutil.copy2(source, target)
    return list(mapping.values())


def build_manifests() -> list[Path]:
    files = sorted([p for p in SUBMISSION.iterdir() if p.is_file() and p.name not in {"submission_manifest.csv", "SHA256SUMS.txt"}])
    manifest = SUBMISSION / "submission_manifest.csv"
    descriptions = {
        "Main_Manuscript.docx": "Editable main manuscript",
        "Main_Manuscript.pdf": "Fixed-layout main manuscript",
        "Supplementary_Information.docx": "Editable supplementary information",
        "Supplementary_Information.pdf": "Fixed-layout supplementary information",
        "SQRCD_counterfactual_benchmark_V13_data_and_code.zip": "Complete machine-readable data and code archive",
        "SQRCD_V13_journal_neutral_cover_letter.docx": "Editable journal-neutral cover letter",
        "SQRCD_V13_journal_neutral_cover_letter.pdf": "Fixed-layout journal-neutral cover letter",
        "SQRCD_V13_submission_and_repository_update_guide.docx": "Submission and public-repository update guide",
        "SQRCD_V13_submission_and_repository_update_guide.pdf": "Fixed-layout submission and repository guide",
    }
    with manifest.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["file", "description", "bytes", "sha256", "submission_role"])
        for path in files:
            role = "Upload or retain as indicated in the guide"
            writer.writerow([path.name, descriptions.get(path.name, "Supporting submission material"), path.stat().st_size, sha256(path), role])
    sums = SUBMISSION / "SHA256SUMS.txt"
    sums.write_text("\n".join(f"{sha256(path)}  {path.name}" for path in files + [manifest]) + "\n", encoding="utf-8")
    return [manifest, sums]


def build_submission_zip() -> Path:
    archive = V13 / "SQRCD_counterfactual_benchmark_V13_submission_package.zip"
    with zipfile.ZipFile(archive, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as output:
        for path in sorted(SUBMISSION.iterdir()):
            if path.is_file():
                output.write(path, Path("submission") / path.name)
        for path in sorted(REPOSITORY.iterdir()):
            if path.is_file():
                output.write(path, Path("repository_update") / path.name)
    return archive


def main() -> None:
    SUBMISSION.mkdir(parents=True, exist_ok=True)
    REPOSITORY.mkdir(parents=True, exist_ok=True)
    copy_submission_files()
    cover = build_cover_letter()
    guide = build_guide()
    write_text_materials()
    manifests = build_manifests()
    package = build_submission_zip()
    overall = V13 / "V13_FINAL_SHA256SUMS.txt"
    targets = [
        MANU / "SQRCD_counterfactual_benchmark_V13_main_manuscript.docx",
        MANU / "SQRCD_counterfactual_benchmark_V13_main_manuscript.pdf",
        MANU / "SQRCD_counterfactual_benchmark_V13_supplementary_information.docx",
        MANU / "SQRCD_counterfactual_benchmark_V13_supplementary_information.pdf",
        *cover, *guide, *manifests, package,
    ]
    overall.write_text("\n".join(f"{sha256(path)}  {path.relative_to(V13)}" for path in targets) + "\n", encoding="utf-8")
    print(package)


if __name__ == "__main__":
    main()
