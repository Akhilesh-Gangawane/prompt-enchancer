import streamlit as st
from prompt_enhancer import PromptEnhancer

def main():
    st.set_page_config(page_title="Guided Visual Prompt Builder", layout="wide")

    st.title("Guided Visual Prompt Builder (GVPB)")
    st.caption("Pre-generation intelligence layer for ComfyUI inside AutoLaunch")

    if "enhancer" not in st.session_state:
        st.session_state.enhancer = PromptEnhancer()
        st.session_state.step = 1
        st.session_state.scene_spec = {}
        st.session_state.missing_attributes = []
        st.session_state.questions = []
        st.session_state.answers = {}

    # ========== STEP 1: Feature Brief Input ==========
    if st.session_state.step == 1:
        st.header("Step 1: Feature Brief")
        st.write("Input the feature details to generate the initial visual intent.")
        
        feature = st.text_input("Feature Name", "Community Dashboard 2.0")
        benefit = st.text_input("Core Benefit", "Real-time analytics and user insights")
        audience = st.text_input("Target Audience", "Community managers")
        
        col1, col2 = st.columns(2)
        with col1:
            brand_primary = st.text_input("Primary Brand Color (Hex or Name)", "#3730A3")
        with col2:
            brand_secondary = st.text_input("Secondary Brand Color (Hex or Name)", "#0F9E6E")
        
        if st.button("Generate Visual Intent", type="primary"):
            brief = {
                "feature": feature,
                "benefit": benefit,
                "audience": audience,
            }
            
            # 1. Visual Intent Generation
            intent = st.session_state.enhancer.generate_visual_intent(brief)
            intent["branding"] = {
                "primary": brand_primary,
                "secondary": brand_secondary
            }
            
            st.session_state.scene_spec = intent
            
            # 2. Missing Attribute Detection
            missing = st.session_state.enhancer.detect_missing_attributes(intent)
            st.session_state.missing_attributes = missing
            
            # 3. Generating Questions (only for what isn't auto-filled immediately or where ambiguity is high)
            all_questions = st.session_state.enhancer.determine_questions(missing)
            
            # Ask all missing questions to give user full control
            st.session_state.questions = all_questions
            
            if len(all_questions) > 0:
                st.session_state.step = 2
            else:
                st.session_state.step = 3
                
            st.rerun()

    # ========== STEP 2: Question Loop ==========
    elif st.session_state.step == 2:
        st.header("Step 2: Clarify Visual Intent")
        st.info("We need a few more details to perfect your ComfyUI prompt.")
        
        with st.form("questions_form"):
            for attr, question in st.session_state.questions:
                st.session_state.answers[attr] = st.text_input(question)
                
            submitted = st.form_submit_button("Continue to Compilation")
            if submitted:
                st.session_state.step = 3
                st.rerun()

    # ========== STEP 3: Scene Specification & Prompt Compiler ==========
    elif st.session_state.step == 3:
        st.header("Step 3: Compiled Output for ComfyUI")
        
        # 4. Auto-Fill & Scene Specification Update
        spec = st.session_state.enhancer.auto_fill(
            st.session_state.scene_spec, 
            st.session_state.missing_attributes, 
            st.session_state.answers
        )
        
        col1, col2 = st.columns([1, 1])
        with col1:
            st.subheader("Scene Specification (JSON format)")
            st.json(spec)
            
        with col2:
            st.subheader("Final ComfyUI Prompts")
            
            # 5. Prompt Compiler
            pos_prompt, neg_prompt = st.session_state.enhancer.compile_prompt(spec)
            
            st.text_area("Positive Prompt", pos_prompt, height=150)
            st.text_area("Negative Prompt", neg_prompt, height=100)
            
            st.markdown("### Integration Code Snippet")
            st.code(f"""// Example AutoLaunch Integration:
const prompt = "{pos_prompt}";
workflow['prompt_node']['inputs']['text'] = prompt;
            """, language="javascript")
        
        if st.button("Start Over"):
            for key in list(st.session_state.keys()):
                del st.session_state[key]
            st.rerun()

if __name__ == "__main__":
    main()
