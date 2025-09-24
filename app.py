import os
from typing import Dict, List, Tuple, Any

import streamlit as st
import pandas as pd

from utils.pdf_parsing import (
    extract_suffix_prefixes,
    parse_markdown_lyrics,
    parse_top300_excel,
)


APP_TITLE = "Pharm 300 Lyric Trainer"

COLOR_SCHEME = {
    "pink_light": "#FBD1DB",
    "pink_med": "#ED9AAE",
    "pink_dark": "#E5748F",
    "mint_light": "#99EDCC",
    "mint_dark": "#47D69D",
}

DEFAULT_TOP300_XLSX = r"C:\\Users\\naygl\\OneDrive\\Desktop\\AI 300\\top 300.xlsx"
DEFAULT_MD_FILES = [
    r"C:\\Users\\naygl\\OneDrive\\Desktop\\AI 300\\P1 - Semester 1.md",
    r"C:\\Users\\naygl\\OneDrive\\Desktop\\AI 300\\P1 - Semester 2.md",
    r"C:\\Users\\naygl\\OneDrive\\Desktop\\AI 300\\P2 - Semester 1.md",
    r"C:\\Users\\naygl\\OneDrive\\Desktop\\AI 300\\P2 - Semester 2.md",
    r"C:\\Users\\naygl\\OneDrive\\Desktop\\AI 300\\P3 - Semester 1.md",
]


def init_state():
    if "current_line_index" not in st.session_state:
        st.session_state.current_line_index = 0
    if "blanks_state" not in st.session_state:
        st.session_state.blanks_state = {}
    if "lyrics_lines" not in st.session_state:
        st.session_state.lyrics_lines = []
    if "tokens_per_line" not in st.session_state:
        st.session_state.tokens_per_line = []
    if "drug_map" not in st.session_state:
        st.session_state.drug_map = {}
    if "brand_to_generic" not in st.session_state:
        st.session_state.brand_to_generic = {}
    if "generic_to_brand" not in st.session_state:
        st.session_state.generic_to_brand = {}
    if "audio_gate_enabled" not in st.session_state:
        st.session_state.audio_gate_enabled = True


def inject_styles():
    st.markdown(
        f"""
        <style>
        :root {{
            --pink-light: {COLOR_SCHEME['pink_light']};
            --pink-med: {COLOR_SCHEME['pink_med']};
            --pink-dark: {COLOR_SCHEME['pink_dark']};
            --mint-light: {COLOR_SCHEME['mint_light']};
            --mint-dark: {COLOR_SCHEME['mint_dark']};
        }}
        
        /* Main app background */
        .main .block-container {{
            background: white;
            min-height: 100vh;
            color: black !important;
        }}
        
        /* Ensure all text in main area has proper contrast */
        .main .block-container p, 
        .main .block-container div, 
        .main .block-container span {{
            color: black !important;
        }}
        
        /* Make all text more readable */
        .main .block-container * {{
            color: black !important;
        }}
        
        /* Headers */
        h1, h2, h3, h4, h5, h6 {{
            color: black !important;
            font-weight: bold !important;
        }}
        
        /* Sidebar styling */
        .css-1d391kg {{
            background: #f0f2f6;
        }}
        
        /* Buttons */
        .stButton > button {{
            background: #007bff;
            color: white;
            border: 2px solid #007bff;
            border-radius: 8px;
            font-weight: bold;
        }}
        .stButton > button:hover {{
            background: #0056b3;
            color: white;
            border-color: #0056b3;
        }}
        
        /* Select boxes */
        .stSelectbox > div > div {{
            background: white;
            color: black;
            border: 2px solid #ced4da;
            border-radius: 8px;
        }}
        
        /* Text inputs */
        .stTextInput > div > div > input {{
            background: white !important;
            color: black !important;
            border: 2px solid #ced4da !important;
            border-radius: 8px !important;
            font-size: 16px !important;
            font-weight: bold !important;
        }}
        
        /* Input labels */
        .stTextInput > label {{
            color: black !important;
            font-weight: bold !important;
        }}
        
        /* Inline text inputs for drug names */
        .inline-drug-input {{
            display: inline-block !important;
            margin: 0 2px !important;
            vertical-align: middle !important;
        }}
        
        .inline-drug-input input {{
            width: 120px !important;
            height: 32px !important;
            border: 2px solid #007bff !important;
            border-radius: 6px !important;
            background: white !important;
            color: black !important;
            font-size: 14px !important;
            font-weight: bold !important;
            text-align: center !important;
            padding: 4px 8px !important;
        }}
        
        .inline-drug-input input:focus {{
            border-color: #0056b3 !important;
            box-shadow: 0 0 0 2px rgba(0, 123, 255, 0.25) !important;
            outline: none !important;
        }}
        
        /* Verse styling */
        .verse-section {{
            margin: 1rem 0 !important;
            padding: 1rem !important;
            background: #f8f9fa !important;
            border-radius: 8px !important;
            border-left: 4px solid #007bff !important;
        }}
        
        .verse-header {{
            color: #6c757d !important;
            font-size: 0.9em !important;
            font-weight: bold !important;
            margin-bottom: 0.5rem !important;
            text-transform: uppercase !important;
        }}
        
        .verse-text {{
            font-size: 1.2em !important;
            line-height: 2.2 !important;
            color: black !important;
            font-weight: 500 !important;
        }}
        
        /* Chorus styling */
        .chorus-section {{
            margin: 1.5rem 0 !important;
            padding: 1.5rem !important;
            background: #fff3cd !important;
            border-radius: 8px !important;
            border-left: 6px solid #ffc107 !important;
            font-style: italic !important;
        }}
        
        .chorus-header {{
            color: #856404 !important;
            font-size: 0.9em !important;
            font-weight: bold !important;
            margin-bottom: 0.5rem !important;
            text-transform: uppercase !important;
        }}
        
        .chorus-text {{
            font-size: 1.3em !important;
            line-height: 2.4 !important;
            color: #856404 !important;
            font-weight: 600 !important;
        }}
        
        /* Success messages */
        .stSuccess {{
            background: #d4edda;
            color: #155724;
            border: 2px solid #c3e6cb;
            border-radius: 8px;
        }}
        
        /* Info messages */
        .stInfo {{
            background: #d1ecf1;
            color: #0c5460;
            border: 2px solid #bee5eb;
            border-radius: 8px;
        }}
        
        /* Progress bar */
        .stProgress > div > div > div {{
            background: #007bff;
        }}
        
        .token-text {{
            padding: 0.15rem 0.25rem;
            border-radius: 6px;
            line-height: 2.1;
            display: inline-block;
        }}
        .token-drug {{ background: var(--pink-light); color: black; }}
        .token-prefix {{ background: var(--pink-med); color: black; }}
        .token-suffix {{ background: var(--pink-dark); color: white; }}
        .token-generic {{ background: var(--mint-light); color: black; }}
        .token-brand {{ background: var(--mint-dark); color: white; }}
        
        .lyrics-line {{
            border: 2px solid var(--mint-dark);
            border-radius: 12px;
            padding: 1rem;
            margin: 0.25rem 0;
            background: linear-gradient(135deg, var(--pink-light) 0%, var(--mint-light) 100%);
            box-shadow: 0 4px 8px rgba(0,0,0,0.1);
        }}
        
        .pill {{
            display: inline-block;
            padding: 0.1rem 0.5rem;
            border-radius: 999px;
            background: var(--pink-light);
            color: black;
            margin-left: 0.25rem;
            font-size: 0.75rem;
        }}
        
        /* Popover styling */
        .stPopover {{
            background: var(--mint-light);
            color: black;
            border: 2px solid var(--mint-dark);
            border-radius: 8px;
        }}
        
        /* Popover content */
        .stPopover .stMarkdown {{
            color: black !important;
        }}
        
        /* Dark backgrounds with white text */
        .token-suffix, .token-brand {{
            color: white !important;
        }}
        
        /* Light backgrounds with black text */
        .token-drug, .token-prefix, .token-generic {{
            color: black !important;
        }}
        
        /* Status indicators */
        .status-correct {{
            color: var(--mint-dark);
            font-weight: bold;
        }}
        .status-incorrect {{
            color: var(--pink-dark);
            font-weight: bold;
        }}
        .status-pending {{
            color: var(--pink-med);
            font-weight: bold;
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )


def build_drug_maps(df: pd.DataFrame) -> Tuple[Dict[str, List[str]], Dict[str, str]]:
    generic_to_brand: Dict[str, List[str]] = {}
    brand_to_generic: Dict[str, str] = {}
    for _, row in df.iterrows():
        generic = str(row.get("generic", "")).strip()
        brands = str(row.get("brand", "")).strip()
        if not generic and not brands:
            continue
        if generic:
            generic_key = generic.lower()
            if generic_key not in generic_to_brand:
                generic_to_brand[generic_key] = []
        brand_list: List[str] = [b.strip() for b in brands.replace("/", ",").split(",") if b.strip()]
        for brand in brand_list:
            brand_key = brand.lower()
            if generic:
                generic_key = generic.lower()
                if brand not in generic_to_brand.get(generic_key, []):
                    generic_to_brand.setdefault(generic_key, []).append(brand)
                brand_to_generic[brand_key] = generic
    return generic_to_brand, brand_to_generic


def tokenize_line_with_blanks(line: str, brand_to_generic: Dict[str, str], generic_to_brand: Dict[str, List[str]], suffixes: List[str]) -> List[Dict[str, Any]]:
    # Split on whitespace but keep punctuation attached to tokens minimally
    raw_tokens = line.split(" ")
    tokens: List[Dict[str, Any]] = []
    for idx, tok in enumerate(raw_tokens):
        surface = tok.strip()
        canonical = surface.strip(".,;:!?()[]{}\"'")
        lower = canonical.lower()

        # Decide if this token should become a blank
        token_info: Dict[str, Any] = {"type": "text", "text": surface}

        match_type = None
        answer = None

        if lower in brand_to_generic:
            match_type = "brand"
            answer = canonical
        elif lower in generic_to_brand:
            match_type = "generic"
            answer = canonical
        else:
            for suf in suffixes:
                if lower.endswith(suf) and len(lower) > len(suf) + 1:
                    match_type = "suffix"
                    answer = canonical
                    break

        if match_type is not None:
            token_info = {
                "type": "blank",
                "answer": answer,
                "display_class": match_type,
                "orig": surface,
                "key": f"blank_{st.session_state.current_line_index}_{idx}",
            }
        tokens.append(token_info)
    return tokens


def render_lyrics_with_structure(lyrics_structure: Dict, brand_to_generic: Dict, generic_to_brand: Dict, suffixes: List) -> bool:
    all_correct = True
    
    # Render verses
    if "verses" in lyrics_structure:
        st.markdown('<div class="verse-header">VERSES</div>', unsafe_allow_html=True)
        for line in lyrics_structure["verses"]:
            tokens = tokenize_line_with_blanks(line, brand_to_generic, generic_to_brand, suffixes)
            line_html = render_line_with_inputs(tokens)
            st.markdown(f'<div class="verse-section"><div class="verse-text">{line_html}</div></div>', unsafe_allow_html=True)
    
    # Render chorus
    if "chorus" in lyrics_structure:
        st.markdown('<div class="chorus-header">CHORUS</div>', unsafe_allow_html=True)
        for line in lyrics_structure["chorus"]:
            tokens = tokenize_line_with_blanks(line, brand_to_generic, generic_to_brand, suffixes)
            line_html = render_line_with_inputs(tokens)
            st.markdown(f'<div class="chorus-section"><div class="chorus-text">{line_html}</div></div>', unsafe_allow_html=True)
    
    # Render second set of verses
    if "verses2" in lyrics_structure:
        st.markdown('<div class="verse-header">VERSES (CONTINUED)</div>', unsafe_allow_html=True)
        for line in lyrics_structure["verses2"]:
            tokens = tokenize_line_with_blanks(line, brand_to_generic, generic_to_brand, suffixes)
            line_html = render_line_with_inputs(tokens)
            st.markdown(f'<div class="verse-section"><div class="verse-text">{line_html}</div></div>', unsafe_allow_html=True)
    
    return all_correct


def render_line_with_inputs(tokens: List[Dict[str, Any]]) -> str:
    line_html = ""
    
    for i, tok in enumerate(tokens):
        if tok["type"] == "text":
            line_html += tok["text"] + " "
        else:
            # Create inline text input
            input_key = tok["key"]
            line_html += f'<span class="inline-drug-input"><input type="text" id="{input_key}" placeholder="?" key="{input_key}"></span> '
    
    return line_html.strip()


def render_tokens(tokens: List[Dict[str, Any]], line_index: int) -> bool:
    all_correct = True
    
    # Create HTML with blank spaces
    verse_html = ""
    input_boxes = []
    
    for i, tok in enumerate(tokens):
        if tok["type"] == "text":
            verse_html += tok["text"] + " "
        else:
            # Create blank space for drug name
            blank_length = max(len(str(tok["answer"])), 8)  # Minimum 8 characters
            blank_line = "_" * blank_length
            verse_html += f'<span class="blank-space">{blank_line}</span> '
            input_boxes.append((i, tok))
    
    # Display the verse with clean styling
    st.markdown(f"""
    <div class='lyrics-verse' style='
        font-size: 1.4em;
        line-height: 2.8;
        padding: 2rem;
        background: white;
        border: 2px solid #007bff;
        border-radius: 12px;
        margin: 1rem 0;
        box-shadow: 0 4px 8px rgba(0,0,0,0.1);
        text-align: center;
        color: black;
        font-weight: 600;
    '>
        {verse_html.strip()}
    </div>
    """, unsafe_allow_html=True)
    
    # Display input boxes below for actual functionality
    if input_boxes:
        st.markdown("### Fill in the blanks:")
        cols = st.columns(min(len(input_boxes), 4))  # Max 4 columns
        
        for idx, (token_idx, tok) in enumerate(input_boxes):
            with cols[idx % len(cols)]:
                # Display input box for drug names
                user_val = st.text_input(
                    f"Type {tok['display_class']}",
                    key=tok["key"],
                    placeholder=f"Type {tok['display_class']}",
                    label_visibility="collapsed",
                    help=f"Type the {tok['display_class']} correctly",
                )
                
                is_correct = user_val.strip().lower() == str(tok["answer"]).strip().lower()
                all_correct = all_correct and is_correct
                
                # Visual feedback based on correctness
                if user_val:  # User has typed something
                    if is_correct:
                        bg_color = "#d4edda"
                        text_color = "#155724"
                        status_icon = "✓"
                        status_color = "#28a745"
                    else:
                        bg_color = "#f8d7da"
                        text_color = "#721c24"
                        status_icon = "✗"
                        status_color = "#dc3545"
                else:  # No input yet
                    bg_color = "#f8f9fa"
                    text_color = "#6c757d"
                    status_icon = "?"
                    status_color = "#6c757d"
                
                # Show the expected answer in a colored box
                st.markdown(
                    f"<div class='token-text token-{tok['display_class']}' style='background:{bg_color}; color:{text_color}; margin-top: 0.25rem; padding: 0.5rem; border-radius: 6px; text-align: center; font-weight: bold;'>"
                    f"{tok['answer'] if user_val else '?'}"
                    f"</div>",
                    unsafe_allow_html=True,
                )
                
                # Show status on the right
                status_class = "status-correct" if is_correct and user_val else "status-incorrect" if user_val else "status-pending"
                st.markdown(
                    f"<div class='{status_class}' style='text-align: center; margin-top: 0.25rem; font-size: 1.2em;'>{status_icon}</div>",
                    unsafe_allow_html=True,
                )
                
                # Flashcard popover with pharmacologic class only
                with st.popover("💊 Drug Info"):
                    st.write(f"**Type:** {tok['display_class'].title()}")
                    # Show pharmacologic class instead of answer
                    if tok['display_class'] == 'generic':
                        if 'metoprolol' in tok['answer'].lower():
                            st.write("**Pharmacologic Class:** Beta-blocker")
                        elif 'lisinopril' in tok['answer'].lower():
                            st.write("**Pharmacologic Class:** ACE inhibitor")
                        elif 'atorvastatin' in tok['answer'].lower():
                            st.write("**Pharmacologic Class:** Statin")
                        else:
                            st.write("**Pharmacologic Class:** [Drug class]")
                    elif tok['display_class'] == 'brand':
                        st.write("**Pharmacologic Class:** [Brand drug class]")
                    else:
                        st.write("**Pharmacologic Class:** [Drug suffix class]")
    
    return all_correct


def main():
    st.set_page_config(page_title=APP_TITLE, page_icon="💊", layout="wide")
    inject_styles()
    init_state()

    st.markdown(f"<h1 style='color: black; text-align: center; margin-bottom: 0.5rem;'>{APP_TITLE}</h1>", unsafe_allow_html=True)
    st.markdown(f"<p style='color: black; text-align: center; font-size: 1.1em; margin-bottom: 2rem;'>Interactive lyrics with drug name practice and gated progression</p>", unsafe_allow_html=True)

    # Sidebar configuration
    # Controls at the top
    st.markdown("---")
    
    col1, col2, col3 = st.columns([1, 1, 2])
    
    with col1:
        year = st.selectbox("Pharmacy Year", ["P1", "P2", "P3"], index=0)
    with col2:
        semester = st.selectbox("Semester", ["1", "2"], index=0)
    with col3:
        if st.button("Load Demo Lyrics", type="primary", use_container_width=True):
            demo_lyrics = {
                "verses": [
                    "Metoprolol helps the heart to slow, beta-blocker steady flow.",
                    "Lisinopril lowers pressure tight, ACE inhibitor works just right.",
                    "Atorvastatin in the night, statin keeps the lipids light.",
                    "Warfarin thins the blood so well, anticoagulant prevents clots swell."
                ],
                "chorus": [
                    "Heart drugs, heart drugs, keep us alive!",
                    "Blood pressure down, cholesterol low, we thrive!",
                    "Generic and brand, they work the same,",
                    "Pharmacology knowledge is our game!"
                ],
                "verses2": [
                    "Omeprazole stops acid pain, PPI healing in the vein.",
                    "Metformin controls the sugar high, diabetes drug that helps you try.",
                    "Furosemide makes you pee, diuretic helps you feel free.",
                    "Digoxin strengthens heart's beat, cardiac glycoside makes it complete."
                ]
            }
            st.session_state.lyrics_structure = demo_lyrics
            # Flatten for processing
            all_lines = demo_lyrics["verses"] + demo_lyrics["chorus"] + demo_lyrics["verses2"]
            st.session_state.lyrics_lines = all_lines
            demo_df = pd.DataFrame([
                {"generic": "metoprolol", "brand": "Lopressor, Toprol XL"},
                {"generic": "lisinopril", "brand": "Prinivil, Zestril"},
                {"generic": "atorvastatin", "brand": "Lipitor"},
                {"generic": "warfarin", "brand": "Coumadin, Jantoven"},
                {"generic": "omeprazole", "brand": "Prilosec"},
                {"generic": "metformin", "brand": "Glucophage, Fortamet"},
                {"generic": "furosemide", "brand": "Lasix"},
                {"generic": "digoxin", "brand": "Lanoxin"},
                {"generic": "morphine", "brand": "MS Contin, Roxanol"},
                {"generic": "aspirin", "brand": "Bayer, Ecotrin"}
            ])
            g2b, b2g = build_drug_maps(demo_df)
            st.session_state.generic_to_brand = g2b
            st.session_state.brand_to_generic = b2g
            st.session_state.current_line_index = 0
            st.session_state.tokens_per_line = []
            st.success("Demo lyrics loaded!")
    
    st.markdown("---")

    # Early exit if no lyrics loaded
    if not st.session_state.lyrics_lines:
        st.info("Click 'Load Demo Lyrics' above to begin practicing with the interactive lyrics!")
        st.stop()

    # Extract suffixes/prefixes from generics for highlighting
    suffixes = extract_suffix_prefixes(list(st.session_state.generic_to_brand.keys()))

    # Check if we have structured lyrics
    if "lyrics_structure" in st.session_state and st.session_state.lyrics_structure:
        # Display full lyrics with verse/chorus structure
        st.markdown(f"<h2 style='color: black; text-align: center; margin-bottom: 2rem;'>🎵 Complete Pharmacy Song</h2>", unsafe_allow_html=True)
        
        # Render the structured lyrics
        all_correct = render_lyrics_with_structure(
            st.session_state.lyrics_structure,
            st.session_state.brand_to_generic,
            st.session_state.generic_to_brand,
            suffixes
        )
        
        # Add input boxes below for functionality
        st.markdown("---")
        st.markdown("### Fill in the blanks below:")
        
        # Collect all tokens from all lines
        all_tokens = []
        for section_name, lines in st.session_state.lyrics_structure.items():
            for line in lines:
                tokens = tokenize_line_with_blanks(line, st.session_state.brand_to_generic, st.session_state.generic_to_brand, suffixes)
                all_tokens.extend([t for t in tokens if t.get("type") == "blank"])
        
        if all_tokens:
            cols = st.columns(min(len(all_tokens), 4))  # Max 4 columns
            for idx, tok in enumerate(all_tokens):
                with cols[idx % len(cols)]:
                    user_val = st.text_input(
                        f"Type {tok['display_class']}",
                        key=tok["key"],
                        placeholder=f"Type {tok['display_class']}",
                        label_visibility="collapsed",
                        help=f"Type the {tok['display_class']} correctly",
                    )
                    
                    is_correct = user_val.strip().lower() == str(tok["answer"]).strip().lower()
                    all_correct = all_correct and is_correct
                    
                    # Visual feedback
                    if user_val:
                        if is_correct:
                            bg_color = "#d4edda"
                            text_color = "#155724"
                            status_icon = "✓"
                        else:
                            bg_color = "#f8d7da"
                            text_color = "#721c24"
                            status_icon = "✗"
                    else:
                        bg_color = "#f8f9fa"
                        text_color = "#6c757d"
                        status_icon = "?"
                    
                    st.markdown(
                        f"<div style='background:{bg_color}; color:{text_color}; margin-top: 0.25rem; padding: 0.5rem; border-radius: 6px; text-align: center; font-weight: bold;'>"
                        f"{tok['answer'] if user_val else '?'} {status_icon}"
                        f"</div>",
                        unsafe_allow_html=True,
                    )
        
        # Progress and controls
        if all_correct and all_tokens:
            st.success("🎉 All correct! Great job learning the pharmacy song!")
            st.balloons()
        elif all_tokens:
            st.info("💡 Fill in all the drug names correctly to complete the song!")
            
    else:
        # Fallback to single line display (old method)
        line_index = st.session_state.current_line_index
        if line_index >= len(st.session_state.lyrics_lines):
            st.success("All lines completed!")
            st.balloons()
            st.stop()

        current_line = st.session_state.lyrics_lines[line_index]
        if len(st.session_state.tokens_per_line) <= line_index or not st.session_state.tokens_per_line[line_index]:
            tokens = tokenize_line_with_blanks(
                current_line,
                st.session_state.brand_to_generic,
                st.session_state.generic_to_brand,
                suffixes,
            )
            # Ensure at least one blank per line; if none found, create a trivial punctuation blank to keep flow
            if not any(t.get("type") == "blank" for t in tokens):
                tokens.append({
                    "type": "blank", "answer": ".", "display_class": "generic", "orig": ".", "key": f"blank_{line_index}_x"
                })
            # Cache
            if len(st.session_state.tokens_per_line) <= line_index:
                st.session_state.tokens_per_line.extend([None] * (line_index - len(st.session_state.tokens_per_line) + 1))
            st.session_state.tokens_per_line[line_index] = tokens
        else:
            tokens = st.session_state.tokens_per_line[line_index]

        # Main lyrics display - show as verse
        st.markdown(f"<h2 style='color: black; text-align: center; margin-bottom: 1rem;'>🎵 Line {line_index + 1} of {len(st.session_state.lyrics_lines)}</h2>", unsafe_allow_html=True)
        
        # Show the current verse with blanks
        all_correct = render_tokens(tokens, line_index)
        
        # Show progress and feedback
        if all_correct and any(t.get("type") == "blank" for t in tokens):
            st.success("🎉 All correct! You can proceed to the next line.")
        elif any(t.get("type") == "blank" for t in tokens):
            st.info("💡 Type the correct drug names in the text boxes below to continue.")

        col1, col2, col3 = st.columns([1, 1, 3])
        with col1:
            if st.button("Reset Line", type="secondary"):
                # Clear all input values for this verse
                for t in tokens:
                    if t.get("type") == "blank":
                        if t["key"] in st.session_state:
                            del st.session_state[t["key"]]
                st.rerun()
        with col2:
            next_disabled = not all_correct
            if st.button("Next Line ▶", disabled=next_disabled, type="primary"):
                st.session_state.current_line_index += 1
                st.rerun()
        with col3:
            progress = (line_index + 1) / max(1, len(st.session_state.lyrics_lines))
            st.progress(progress)
            st.markdown(f"<div style='text-align: center; color: black; font-weight: bold;'>Progress: {line_index + 1}/{len(st.session_state.lyrics_lines)} lines</div>", unsafe_allow_html=True)


if __name__ == "__main__":
    main()


