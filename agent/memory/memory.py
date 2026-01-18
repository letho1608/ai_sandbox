from typing import List, Dict, Any
import json
import os

class Memory:
    def __init__(self):
        self.history: List[Dict[str, Any]] = []
        self.lessons: List[Dict[str, Any]] = []
        self.rules: List[str] = []
        self.user_goals: List[str] = []

    def add_trial(self, hypothesis: str, commands: List[str], result: str, evaluation: Dict[str, Any]):
        entry = {
            "type": "trial",
            "hypothesis": hypothesis,
            "commands": commands,
            "result": result,
            "evaluation": evaluation
        }
        self.history.append(entry)

    def add_lesson(self, failure_pattern: str, lesson: str, rule: str):
        entry = {
            "type": "lesson",
            "failure_pattern": failure_pattern,
            "lesson": lesson,
            "rule": rule
        }
        self.lessons.append(entry)
        self.rules.append(rule)

    def get_context(self) -> str:
        """
        Summarizes history for the AI Context.
        """
        context = "HISTORY:\n"
        for item in self.history:
            context += f"- Tried: {item['hypothesis']}\n"
            context += f"  Result: {item['evaluation'].get('reason', 'Unknown')}\n"
        
        if self.rules:
            context += "\nLEARNED RULES:\n"
            for rule in self.rules:
                context += f"- {rule}\n"
        
        return context
    
    def save(self, path: str):
         # Ensure directory exists
         os.makedirs(os.path.dirname(path), exist_ok=True)
         
         with open(path, 'w', encoding='utf-8') as f:
             data = {
                 "history": self.history,
                 "lessons": self.lessons,
                 "rules": self.rules,
                 "user_goals": self.user_goals
             }
             json.dump(data, f, indent=2, ensure_ascii=False)

    def load(self, path: str):
        """Loads memory from a JSON file."""
        try:
            with open(path, 'r', encoding='utf-8') as f:
                data = json.load(f)
                self.history = data.get("history", [])
                self.lessons = data.get("lessons", [])
                self.rules = data.get("rules", [])
                self.user_goals = data.get("user_goals", [])
                print(f"[Memory] Loaded context: {len(self.history)} trials, {len(self.rules)} rules, {len(self.user_goals)} past goals.")
        except FileNotFoundError:
            print("[Memory] No previous memory found. Starting fresh.")
        except Exception as e:
            print(f"[Memory] Error loading memory: {e}")
