import streamlit as st
from prompt_enhancer import PromptEnhancer

def main():
    st.set_page_config(page_title="Guided Prompt & Post Builder", layout="centered")

    st.title("Guided Prompt & Post Builder")
    st.caption("Powered by local Llama 3.2 via Ollama")

    if "enhancer" not in st.session_state:
        st.session_state.enhancer = PromptEnhancer()
        st.session_state.step = 1
        st.session_state.initial_prompt = ""
        st.session_state.questions = []
        st.session_state.answers = {}
        st.session_state.active_question_index = 0
        st.session_state.final_output = None

    # ========== STEP 1: Initial Prompt ==========
    if st.session_state.step == 1:
        st.header("Step 1: Your Idea")
        st.write("What kind of post or image do you want to create? Be as vague or specific as you like.")
        
        user_idea = st.text_area("Initial Idea", placeholder="e.g. A post about my new productivity app...")
        color_palette = st.text_input("Preferred Color Palette", placeholder="e.g. Cyberpunk neon, warm pastels, corporate blue & white...")
        
        if st.button("Analyze Idea", type="primary"):
            if not user_idea.strip():
                st.warning("Please enter an idea first.")
                return
                
            with st.spinner("Llama 3.2 is analyzing your idea..."):
                combined_idea = f"Idea: {user_idea.strip()}"
                if color_palette.strip():
                    combined_idea += f"\nPreferred Color Palette: {color_palette.strip()}"
                    
                st.session_state.initial_prompt = combined_idea
                questions = st.session_state.enhancer.analyze_prompt(combined_idea)
                
                if questions:
                    st.session_state.questions = questions
                    st.session_state.step = 2
                    st.rerun()
                else:
                    # Skip to end if no questions generated (unlikely but possible)
                    st.session_state.step = 3
                    st.rerun()

    # ========== STEP 2: One-by-One Question Loop ==========
    elif st.session_state.step == 2:
        st.header("Step 2: Clarifying Details")
        st.progress((st.session_state.active_question_index) / len(st.session_state.questions))
        
        idx = st.session_state.active_question_index
        current_question = st.session_state.questions[idx]
        
        st.subheader(f"Question {idx + 1} of {len(st.session_state.questions)}")
        st.write(current_question)
        
        with st.form(key=f"q_form_{idx}"):
            user_answer = st.text_input("Your Response")
            
            col1, col2 = st.columns([1, 4])
            with col1:
                submitted = st.form_submit_button("Next")
            with col2:
                skipped = st.form_submit_button("Skip")
                
            if submitted or skipped:
                st.session_state.answers[current_question] = user_answer.strip() if submitted and user_answer.strip() else "Not specified."
                st.session_state.active_question_index += 1
                
                # Check if we reached the last question
                if st.session_state.active_question_index >= len(st.session_state.questions):
                    st.session_state.step = 3
                st.rerun()

    # ========== STEP 3: Final Output ==========
    elif st.session_state.step == 3:
        st.header("Step 3: Final Results")
        
        if st.session_state.final_output is None:
            with st.spinner("Llama 3.2 is crafting your post and image prompt..."):
                st.session_state.final_output = st.session_state.enhancer.generate_final_output(
                    st.session_state.initial_prompt, 
                    st.session_state.answers
                )
                st.rerun()
        else:
            final = st.session_state.final_output
            
            st.subheader("Social Media Post")
            st.info(final.get("social_post", ""))
            
            st.subheader("ComfyUI Image Prompt")
            st.text_area("Positive Prompt", final.get("positive_prompt", ""), height=150)
            st.text_area("Negative Prompt", final.get("negative_prompt", ""), height=80)
            
            st.markdown("---")
            if st.button("Start Over"):
                for key in list(st.session_state.keys()):
                    del st.session_state[key]
                st.rerun()

if __name__ == "__main__":
    main()
