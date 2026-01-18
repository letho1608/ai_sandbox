import os
import json
import google.generativeai as genai
from typing import Dict, Any, Optional
from agent.prompts import AgentPrompts

class GeminiClient:
    def __init__(self, api_key: Optional[str] = None, model_name: Optional[str] = None):
        self.api_key = api_key or os.getenv("GEMINI_API_KEY")
        if not self.api_key:
             # Just a warning, not blocking initialization unless used
             print("WARNING: GEMINI_API_KEY is not set.")
        else:
            genai.configure(api_key=self.api_key)
        
        # Priority: explicit arg > env var > default
        self.model_name = model_name or os.getenv("GEMINI_MODEL") or "gemini-1.5-flash"
        print(f"[GeminiClient] Using model: {self.model_name}")
        self.model = genai.GenerativeModel(self.model_name)

    def generate(self, prompt: str, schema: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Generates content from Gemini, enforcing JSON output.
        """
        try:
            # Configure generation config for JSON
            generation_config = {"response_mime_type": "application/json"}
            
            response = self.model.generate_content(
                prompt,
                generation_config=generation_config
            )
            
            return json.loads(response.text)
        except Exception as e:
            print(f"Error calling Gemini: {e}")
            # Fallback or error handling
            return {"error": str(e)}

    def generate_hypothesis(self, goal: str, context: str) -> Dict[str, Any]:
        prompt = AgentPrompts.hypothesis_gen(goal, context)
        return self.generate(prompt)

    def generate_plan(self, hypothesis: Dict[str, Any]) -> Dict[str, Any]:
        prompt = AgentPrompts.plan_gen(hypothesis)
        return self.generate(prompt)

    def evaluate_result(self, hypothesis: Dict[str, Any], result: str, expected: str) -> Dict[str, Any]:
        prompt = AgentPrompts.evaluation_gen(hypothesis, result, expected)
        return self.generate(prompt)

    def learn_from_failure(self, error_log: str) -> Dict[str, Any]:
        prompt = AgentPrompts.learning_gen(error_log)
        return self.generate(prompt)
