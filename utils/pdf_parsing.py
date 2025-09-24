import re
from typing import List

import pandas as pd


def _read_pdf_text(path: str) -> List[str]:
    try:
        from pypdf import PdfReader  # Lazy import to avoid hard dependency when not using PDFs
    except Exception as exc:
        raise ImportError(
            "pypdf is required to read PDFs. Install with 'pip install pypdf' or select a non-PDF lyrics/reference source."
        ) from exc

    reader = PdfReader(path)
    lines: List[str] = []
    for page in reader.pages:
        text = page.extract_text() or ""
        for raw_line in text.splitlines():
            line = raw_line.strip()
            if line:
                lines.append(line)
    return lines


def parse_lyrics_pdf(path: str) -> List[str]:
    lines = _read_pdf_text(path)
    # Basic cleanup: remove headers/footers heuristically
    cleaned: List[str] = []
    for ln in lines:
        if len(ln) < 2:
            continue
        if re.match(r"^\s*page\s*\d+", ln, flags=re.I):
            continue
        cleaned.append(ln)
    return cleaned


def parse_top300_pdf(path: str) -> pd.DataFrame:
    lines = _read_pdf_text(path)
    # Heuristic extraction: each line may contain brand - generic or generic - brand
    records = []
    for ln in lines:
        # Try split by dash or tab
        parts = re.split(r"\s+-\s+|\t|\s{2,}", ln)
        parts = [p.strip() for p in parts if p.strip()]
        if len(parts) == 2:
            # Guess which is generic: lower-case heavy tokens are often generic
            a, b = parts
            score_a_generic = sum(1 for c in a if c.islower())
            score_b_generic = sum(1 for c in b if c.islower())
            if score_a_generic >= score_b_generic:
                generic = a
                brand = b
            else:
                generic = b
                brand = a
            records.append({"generic": generic, "brand": brand})
        elif len(parts) > 2:
            # Fallback: first token generic, rest brand variants
            generic = parts[0]
            brand = ", ".join(parts[1:])
            records.append({"generic": generic, "brand": brand})
    df = pd.DataFrame.from_records(records)
    if not {"generic", "brand"}.issubset(df.columns):
        df = pd.DataFrame(columns=["generic", "brand"])  # empty fallback
    return df


def parse_top300_excel(path: str) -> pd.DataFrame:
    """Parse an Excel workbook for Top 300 brand/generic mapping.

    Heuristics:
    - Search all sheets
    - Normalize column names to lowercase without spaces
    - Accept columns like: generic, genericname, brand, brandname, trade, brandnames
    - If multiple brand columns exist, combine into a comma-separated string
    """
    try:
        xls = pd.ExcelFile(path)
    except Exception:
        return pd.DataFrame(columns=["generic", "brand"])  # fallback empty

    frames: List[pd.DataFrame] = []
    for sheet in xls.sheet_names:
        try:
            df = xls.parse(sheet)
        except Exception:
            continue
        if df.empty:
            continue
        # Normalize columns
        rename_map = {c: str(c).strip().lower().replace(" ", "") for c in df.columns}
        df = df.rename(columns=rename_map)
        cols = set(df.columns)
        # Identify generic column
        generic_col = None
        for cand in ["generic", "genericname", "genericnames", "nonproprietary", "nonproprietaryname"]:
            if cand in cols:
                generic_col = cand
                break
        # Identify brand columns (could be multiple)
        brand_cols = [c for c in ["brand", "brandname", "brandnames", "trade", "tradename"] if c in cols]

        if generic_col is None:
            continue
        if not brand_cols:
            # Try to find something like 'brand (trade)'
            brand_cols = [c for c in df.columns if "brand" in c]

        if not brand_cols:
            df2 = pd.DataFrame({
                "generic": df[generic_col].astype(str),
                "brand": "",
            })
        else:
            combined_brand = df[brand_cols].apply(lambda r: ", ".join([str(x) for x in r if pd.notna(x) and str(x).strip() != ""]).strip(), axis=1)
            df2 = pd.DataFrame({
                "generic": df[generic_col].astype(str),
                "brand": combined_brand,
            })
        frames.append(df2)

    if not frames:
        return pd.DataFrame(columns=["generic", "brand"])

    out = pd.concat(frames, ignore_index=True)
    out["generic"] = out["generic"].fillna("").astype(str).str.strip()
    out["brand"] = out["brand"].fillna("").astype(str).str.strip()
    # Drop empty rows
    out = out[(out["generic"] != "") | (out["brand"] != "")]
    return out


def extract_suffix_prefixes(generic_keys: List[str]) -> List[str]:
    # Common pharm suffixes; also derive from generics present
    known_suffixes = [
        "pril",  # ACE inhibitors
        "sartan",  # ARBs
        "olol",  # beta blockers
        "pine",  # dihydropyridine CCBs (overlaps)
        "azole",  # antifungals
        "floxacin",  # fluoroquinolones
        "mycin",  # macrolides (approx)
        "cillin",  # penicillins
        "gliptin",  # DPP-4 inhibitors
        "gliflozin",  # SGLT2 inhibitors
        "prazole",  # PPIs
        "tidine",  # H2 blockers
        "statin",  # statins
        "caine",  # local anesthetics
    ]
    # Add any 4+ letter terminals from generics with hyphens/combined forms
    for gen in generic_keys:
        for size in [6, 5, 4]:
            if len(gen) > size:
                suf = gen[-size:]
                if suf.isalpha() and suf not in known_suffixes:
                    known_suffixes.append(suf)
                break
    # Dedup and sort by length desc to match longest first
    dedup = sorted(set(known_suffixes), key=lambda s: (-len(s), s))
    return dedup


def parse_markdown_lyrics(paths: List[str]) -> List[str]:
    """Read one or more Markdown files and return a list of lyric lines.

    - Strips leading/trailing whitespace
    - Skips empty lines and Markdown-only headings/formatting-only lines
    """
    collected: List[str] = []
    for path in paths:
        try:
            with open(path, "r", encoding="utf-8") as f:
                for raw in f.readlines():
                    line = raw.strip()
                    if not line:
                        continue
                    # Skip pure markdown headings or separators
                    if line.startswith("#") and len(line.strip("# ")) == 0:
                        continue
                    if set(line) <= set("-_* "):
                        continue
                    collected.append(line)
        except FileNotFoundError:
            continue
    return collected


