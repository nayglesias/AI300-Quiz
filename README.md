# 📚 Pharm 300 Lyric Trainer - Code Explanation

## 🎯 **What This App Does**
This is a **Streamlit web application** that helps pharmacy students learn drug names through interactive song lyrics! Students fill in blanks with correct drug names (generic/brand) to practice memorization.

---

## 🏗️ **Main Components Structure**

### 🎨 **1. Setup & Styling**
```
📁 Constants & Configuration
├── 🎨 COLOR_SCHEME (pink & mint theme colors)
├── 📂 DEFAULT file paths for Excel/Markdown files
└── 🎵 APP_TITLE: "Pharm 300 Lyric Trainer"

📁 Style Injection (inject_styles())
├── 🎨 CSS for buttons, inputs, text styling
├── 🎵 Special verse/chorus section styling
└── 💊 Drug token highlighting (different colors for generics/brands)
```

### 🧠 **2. Data Management**
```
📁 Session State Management (init_state())
├── 📍 current_line_index (tracks progress)
├── 📝 lyrics_lines (song text)
├── 🔤 tokens_per_line (processed words)
├── 💊 drug_map, brand_to_generic, generic_to_brand
└── 🔊 audio_gate_enabled

📁 Drug Database Processing (build_drug_maps())
├── 📊 Reads Excel file with drug data
├── 🔄 Creates bidirectional drug name mappings
└── 📋 Links generic ↔ brand names
```

### 🎵 **3. Lyrics Processing Engine**
```
📁 Text Tokenization (tokenize_line_with_blanks())
├── ✂️ Splits lyrics into individual words
├── 🔍 Identifies drug names in text
├── 🎯 Converts drug names into "blanks" 
└── 🏷️ Tags each blank with type (generic/brand/suffix)

📁 Rendering System
├── 🎼 render_lyrics_with_structure() - Full song display
├── 📝 render_line_with_inputs() - Individual line inputs
└── 🎨 render_tokens() - Visual token display
```

### 🖥️ **4. User Interface**

#### **📊 Top Controls**
```
🎓 Year Selection (P1/P2/P3)
📅 Semester Selection (1/2)  
🎵 "Load Demo Lyrics" Button
```

#### **🎵 Main Display Modes**

**Mode A: Full Song Structure** 🎼
```
📁 Structured Display
├── 🎵 VERSES section (with special styling)
├── 🎤 CHORUS section (highlighted differently)
├── 🎵 VERSES (CONTINUED) section
└── 📝 Input boxes below for all blanks
```

**Mode B: Line-by-Line Practice** ➡️
```
📁 Progressive Learning
├── 🎯 Shows one line at a time
├── 📝 Input boxes for drug names
├── ✅ Validation feedback (✓/✗/?)
├── 🚫 Gated progression (must be correct to advance)
└── 📊 Progress bar
```

### 🎮 **5. Interactive Features**

#### **💊 Input Validation System**
```
📁 Real-time Feedback
├── ✅ Green background + ✓ for correct answers
├── ❌ Red background + ✗ for wrong answers  
├── ❓ Gray background + ? for empty fields
└── 🎯 Case-insensitive matching
```

#### **📚 Learning Aids**
```
📁 Educational Popover (💊 Drug Info)
├── 🏷️ Shows drug type (Generic/Brand/Suffix)
├── 💊 Displays pharmacologic class
└── 📖 Contextual learning information
```

#### **🎮 Navigation Controls**
```
📁 User Controls
├── 🔄 "Reset Line" - Clear current inputs
├── ▶️ "Next Line" - Advance (only when correct)
├── 📊 Progress tracking
└── 🎉 Success celebrations (balloons!)
```

---

## 🔄 **App Flow**

1. **🚀 Startup**: Load demo lyrics with drug database
2. **🎵 Display**: Show song structure or current line  
3. **✏️ Practice**: Student fills in drug name blanks
4. **✅ Validate**: Real-time feedback on correctness
5. **➡️ Progress**: Advance only when all correct
6. **🎉 Complete**: Celebration when finished!

---

## 🎯 **Key Educational Features**

- **🎵 Musical Memory**: Uses song format for better retention
- **🔄 Spaced Practice**: Line-by-line reinforcement
- **🎨 Visual Learning**: Color-coded drug types
- **✅ Immediate Feedback**: Instant right/wrong validation  
- **🚫 Mastery-Based**: Must be correct to advance
- **📊 Progress Tracking**: Clear advancement indicators

This creates an engaging, gamified learning experience for pharmacy students! 🎓💊
