import json

class PromptEnhancer:
    def __init__(self):
        self.required_attributes = [
            "style",
            "lighting",
            "composition",
            "camera",
            "color_palette"
        ]
        self.auto_fill_rules = {}  # No auto-fill, everything must be asked or remain blank

    def generate_visual_intent(self, feature_brief):
        """
        Converts the feature brief into a high-level visual scene concept.
        In production, this would make an LLM call.
        """
        feature = feature_brief.get("feature", "").lower()
        benefit = feature_brief.get("benefit", "").lower()
        audience = feature_brief.get("audience", "").lower()
        
        # Determine the contextual template focus based on inputs
        if "dashboard" in feature or "analytics" in feature or "data" in benefit:
            focus_type = "technical_ui"
            subject = "futuristic analytics dashboard interface"
            metaphor = "data flowing like glowing streams"
            environment = "dark cyber workspace"
            mood = "efficient and powerful"
        elif "community" in feature or "manager" in audience or "marketing" in benefit:
            focus_type = "marketing_cinematic"
            subject = f"cinematic representation of {feature}"
            metaphor = "people connecting and glowing network nodes"
            environment = "warm inviting modern office"
            mood = "collaborative and inspiring"
        else:
            focus_type = "general_concept"
            subject = f"visual representation of {feature}"
            metaphor = "creative abstraction and dynamic shapes"
            environment = "clean minimal studio environment"
            mood = "inspiring and modern"

        return {
            "intent_focus": focus_type,
            "subject": subject,
            "metaphor": metaphor,
            "environment": environment,
            "style": "",
            "mood": mood,
            "lighting": "",  
            "composition": "",
            "camera": "",
            "color_palette": ""
        }

    def detect_missing_attributes(self, scene_spec):
        """Finds missing fields that are critical for a good image prompt."""
        missing = []
        for attr in self.required_attributes:
            if not scene_spec.get(attr):
                missing.append(attr)
        return missing

    def determine_questions(self, missing_attributes):
        """
        Generates questions for missing attributes.
        Returns a list of tuples: (attribute_name, question_string)
        """
        questions = []
        for attr in missing_attributes:
            if attr == "style":
                questions.append(("style", "Do you want this in a realistic, 3D, or illustrated style?"))
            elif attr == "color_palette":
                questions.append(("color_palette", "Enter the color palette you want (you can list as many colors as you like, e.g., 'deep teal, neon orange, charcoal, gold')"))
            elif attr == "lighting":
                questions.append(("lighting", "Should the lighting be bright and airy, or dark and moody with neon accents?"))
            elif attr == "camera":
                questions.append(("camera", "Do you prefer a close-up macro view or a wide-angle overall view?"))
            elif attr == "composition":
                questions.append(("composition", "Should the main subject be dead-center, or offset to the side?"))
        
        # Rule: Ask all missing questions
        return questions

    def auto_fill(self, scene_spec, missing_attributes, user_answers=None):
        """
        Fills the scene specification using User Answers, then Auto-Fill rules.
        """
        if user_answers is None:
            user_answers = {}
        
        for attr in missing_attributes:
            # 1. Use user answer if provided
            if attr in user_answers and user_answers[attr].strip():
                scene_spec[attr] = user_answers[attr]
            # 2. Use smart auto-fill rule
            elif attr in self.auto_fill_rules:
                scene_spec[attr] = self.auto_fill_rules[attr]
            else:
                scene_spec[attr] = ""  # Leave blank if no user answer and no rule
                    
        return scene_spec

    def compile_prompt(self, scene_spec):
        """
        Compiles the fully specified JSON into a structural ComfyUI prompt string dynamically.
        """
        subject = scene_spec.get("subject", "")
        metaphor = scene_spec.get("metaphor", "")
        environment = scene_spec.get("environment", "")
        style = scene_spec.get("style", "")
        lighting = scene_spec.get("lighting", "")
        camera = scene_spec.get("camera", "")
        composition = scene_spec.get("composition", "")
        color_palette = scene_spec.get("color_palette", "")
        
        branding = scene_spec.get("branding", {})
        branding_colors = []
        if branding:
            for k, v in branding.items():
                if v:
                    branding_colors.append(v)
        
        brand_str = f"brand colors {', '.join(branding_colors)}" if branding_colors else ""
            
        focus = scene_spec.get("intent_focus", "general_concept")
            
        # Context-aware templates mapping
        templates_map = {
            "marketing_cinematic": [
                f"Highly detailed {camera} shot of {subject}" if camera else f"Highly detailed {subject}",
                f"featuring {metaphor}" if metaphor else "",
                style,
                lighting,
                f"set within a {environment}" if environment else "",
                composition,
                f"brand integration: {brand_str}" if brand_str else "",
                f"dominant {color_palette} tones" if color_palette else "",
                "masterpiece, incredible detail, 8k resolution, cinematic lighting, photorealistic"
            ],
            "general_concept": [
                f"{style} concept art of {subject}",
                f"{metaphor}" if metaphor else "",
                f"Location: {environment}" if environment else "",
                f"Lighting: {lighting}" if lighting else "",
                camera,
                composition,
                f"Colors: {color_palette}" if color_palette else "",
                brand_str,
                "trending on artstation, highly detailed, vivid, award winning"
            ],
            "technical_ui": [
                subject,
                metaphor,
                environment,
                f"{lighting} lighting" if lighting and "lighting" not in lighting.lower() else lighting,
                style,
                camera,
                composition,
                color_palette,
                brand_str,
                "8k, raw photo, best quality, ultra highres, crisp UI, perfect geometry"
            ]
        }
        
        # Select the template strictly based on the extracted intent focus
        chosen_template = templates_map.get(focus, templates_map["technical_ui"])
        
        # Filter out empty strings
        prompt_parts = [p.strip() for p in chosen_template if p and p.strip()]
        
        positive_prompt = ", ".join(prompt_parts)
        negative_prompt = "blurry, low quality, distorted UI, text, watermark, rough edges, ugly, washed out"
        
        return positive_prompt, negative_prompt
