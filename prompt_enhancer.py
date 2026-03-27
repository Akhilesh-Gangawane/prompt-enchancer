import json
import requests

class PromptEnhancer:
    def __init__(self):
        self.ollama_url = "http://localhost:11434/api/generate"
        self.model = "llama3.2:latest"
        self.business_context = (
            "TARGET BRAND: Commudle\n"
            "COMMUNITY: Global developer community platform for techies and businesses.\n"
            "BRAND VALUES: Collaboration, Knowledge sharing, Inclusivity, Community-led growth.\n"
            "VISUAL AESTHETICS: Modern, clean, tech-centric, inclusive, vibrant.\n"
            "TONE OF VOICE: Professional, Inspiring, Community-centric, Technical."
        )

    def analyze_prompt(self, initial_prompt):
        """
        Calls Ollama to identify missing details and generate a list of questions
        needed to formulate a complete post/prompt.
        Returns a list of strings (the questions).
        """
        system_prompt = (
            f"BUSINESS CONTEXT:\n{self.business_context}\n\n"
            "You are an expert Event Coordinator, Social Media Planner, and Visual Prompt Engineer. "
            "A user is giving you a brief idea of what they want to create a post about. "
            "Identify 2 to 4 critical questions that you need to ask the user to gather "
            "missing information. "
            "CRITICAL RULES:\n"
            "- If the idea relates to an event, workshop, webinar, or launch, YOU MUST explicitly ask about missing logistical details such as: Date, Time, Venue/Platform, Pricing, or Registration Link.\n"
            "- YOU MUST ask what visual style they prefer for the image (e.g., photorealistic, 3D illustration, text-based, cartoon) if they haven't specified it.\n"
            "- Do not ask for details the user has already provided.\n"
            "- Do not ask for a Color Palette if they have already provided one.\n"
            "Output ONLY a valid JSON object with a single key 'questions' containing a list of strings. "
            "Example: {\"questions\": [\"What visual style do you want for the image (e.g. realistic photo, 3D illustration)?\", \"What is the date and pricing for the workshop?\"]}"
        )
        
        payload = {
            "model": self.model,
            "prompt": f"System: {system_prompt}\n\nUser Idea: {initial_prompt}\n\nJSON Output:",
            "stream": False,
            "format": "json"
        }
        
        try:
            response = requests.post(self.ollama_url, json=payload, timeout=30)
            response.raise_for_status()
            result = response.json()
            response_text = result.get("response", "{}").strip()
            
            data = json.loads(response_text)
            questions = data.get("questions", [])
            
            if isinstance(questions, list) and len(questions) > 0:
                return [str(q) for q in questions][:4]
            else:
                raise ValueError("No questions found in JSON.")
                
        except Exception as e:
            print(f"Ollama Error in analyze_prompt: {e}")
            # Fallback if parsing fails or Ollama is down
            return [
                "What is the core message or benefit you want to highlight?",
                "Who is the specific target audience for this post?",
                "What visual style or vibe do you want for the accompanying image?"
            ]

    def generate_final_output(self, initial_prompt, qa_pairs):
        """
        Generates the final ComfyUI prompt and Social Media Post text.
        """
        qa_text = "\n".join([f"Q: {q}\nA: {a}" for q, a in qa_pairs.items()])
        
        system_prompt = (
            f"BUSINESS CONTEXT:\n{self.business_context}\n\n"
            "You are an expert Social Media Manager and AI Graphic Designer. "
            "Based on the user's initial idea and their answers to your clarifying questions, "
            "generate three items: \n"
            "1. 'social_post': A polished, engaging Social Media Post (LinkedIn/Twitter style) with emojis and hashtags. IT MUST ALIGN WITH THE BUSINESS TONE OF VOICE (Professional, Inspiring, Community-centric, Technical).\n"
            "2. 'positive_prompt': An incredibly detailed, professional, and comma-separated ComfyUI positive prompt. "
            "CRITICAL: If the user is asking for a workshop, event, or announcement, the image MUST be a professional GRAPHIC DESIGN POSTER or FLYER layout. "
            "Use layout keywords like: 'social media poster layout, graphic design, modern typography, clean vector elements, event flyer, text space, professional business aesthetic, 2D'. "
            "Tailor the overall theme to their chosen style, but force it into a cohesive graphic design composition. ENSURE THE MOOD ALIGNS WITH THE BRAND VISUAL AESTHETICS (modern, clean, tech-centric, inclusive, vibrant). Include high-quality modifiers (e.g., 'masterpiece', '8k resolution').\n"
            "3. 'negative_prompt': A detailed ComfyUI negative prompt. You MUST explicitly ban the opposites of their requested style. Ban general bad qualities (e.g., 'blurry, low quality, distorted, watermark', and if it's a poster, ban '3d render, messy text').\n\n"
            "Output MUST be ONLY a valid JSON object with these exact three keys. "
            "Do not include any other text."
        )
        
        payload = {
            "model": self.model,
            "prompt": f"System: {system_prompt}\n\nInitial Idea: {initial_prompt}\n\nClarifying Details:\n{qa_text}\n\nJSON Output:",
            "stream": False,
            "format": "json"
        }
        
        try:
            response = requests.post(self.ollama_url, json=payload, timeout=60)
            response.raise_for_status()
            result = response.json()
            response_text = result.get("response", "{}").strip()
            
            data = json.loads(response_text)
            
            return {
                "social_post": data.get("social_post", "Failed to generate post."),
                "positive_prompt": data.get("positive_prompt", "highly detailed, masterpiece"),
                "negative_prompt": data.get("negative_prompt", "blurry, low quality, distorted, watermark")
            }
        except Exception as e:
            print(f"Ollama Error in generate_final_output: {e}")
            return {
                "social_post": "An error occurred while communicating with the local Ollama instance.",
                "positive_prompt": "An error occurred.",
                "negative_prompt": "An error occurred."
            }
