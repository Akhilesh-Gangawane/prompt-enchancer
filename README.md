# Guided Visual Prompt Builder (GVPB) 🚀

The **Guided Visual Prompt Builder** is a pre-generation intelligence layer designed to sit between a user's feature brief and the image generation pipeline (ComfyUI / Stable Diffusion). It transforms abstract feature intents into detailed, structured, and context-aware visual prompts.

## Key Features

- **Intelligence Layer**: Converts feature briefs (Feature Name, Benefit, Audience) into high-level visual concepts.
- **Guided Flow**: A 3-step structured process that asks for missing visual details (Style, Lighting, Composition, Camera, Color Palette) only when necessary.
- **Dynamic Context-Aware Templates**: The prompt structure explicitly changes based on the feature type (e.g., Technical UI for dashboards, Marketing Cinematic for brand posts).
- **Brand Integration**: Seamlessly incorporates your primary and secondary brand hex colors into the final prompt.
- **Manual Control**: No hardcoded defaults—users have final say on all visual attributes.

## Project Structure

- `app.py`: Streamlit web interface for the guided flow.
- `prompt_enhancer.py`: Core logic for intent generation, attribute detection, and prompt compilation.
- `requirements.txt`: Python package dependencies.
- `.gitignore`: Standard git ignore file for Python and Streamlit environments.

## Setup & Installations

### 1. Create and Activate Virtual Environment
```powershell
python -m venv venv
.\venv\Scripts\activate
```

### 2. Install Dependencies
```powershell
pip install -r requirements.txt
```

### 3. Run the Application
```powershell
streamlit run app.py
```

## How to Use

1. **Step 1: Feature Brief**: Input the name of your feature, its benefit, the audience, and your brand colors.
2. **Step 2: Clarify Visual Intent**: Answer the generated questions to refine the visual style, lighting, and camera angles. Be specific with your color palette!
3. **Step 3: Compiled Output**: Copy the generated Positive and Negative prompts directly into your ComfyUI nodes or Stable Diffusion interface.

---

*Part of the AutoLaunch Intelligence Layer for ComfyUI.*
