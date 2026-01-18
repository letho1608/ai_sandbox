import time
import json
from typing import Dict, Any, List

from agent.gemini_client.client import GeminiClient
from agent.sandbox_bridge.client import SandboxClient
from agent.sandbox_bridge.docker_controller import DockerController
from agent.memory.memory import Memory
from agent.utils.logger import setup_logger

logger = setup_logger("Orchestrator")

class Orchestrator:
    def __init__(self, api_key: str, sandbox_url: str = "http://localhost:8080", container_name: str = "aio-sandbox"):
        self.gemini = GeminiClient(api_key=api_key)
        self.sandbox = SandboxClient(base_url=sandbox_url)
        self.docker_ctrl = DockerController(container_name_or_id=container_name)
        self.memory = Memory()
        
        # Load previous memory if exists
        try:
            self.memory.load("data/agent_data.json")
        except:
            pass
            
        self.max_iterations = 5

    def run(self, goal: str):
        logger.info(f"[START] MISSION: {goal}")
        
        if not self.sandbox.is_alive():
            logger.warning("Sandbox API not reachable. Checking Docker...")
            if self.docker_ctrl.is_running():
                 logger.info("Container is running. Waiting a bit or URL might be wrong.")
            else:
                 logger.error("Container is NOT running. Please start it using 'docker run ...'")
                 return

        for i in range(self.max_iterations):
            logger.info(f"--- ITERATION {i+1}/{self.max_iterations} ---")
            
            # 1. HYPOTHESIZE
            context = self.memory.get_context()
            logger.info("[THINK] Hypothesizing...")
            hypo_resp = self.gemini.generate_hypothesis(goal, context)
            
            if not hypo_resp or "hypotheses" not in hypo_resp or not hypo_resp["hypotheses"]:
                logger.warning("[WARN] No hypotheses generated. Stopping.")
                break
                
            # Pick the first one for simplicity in this MVP
            current_hypo = hypo_resp["hypotheses"][0]
            logger.info(f"[HYPO] Selected: [{current_hypo['id']}] {current_hypo['idea']}")
            logger.info(f"   Expected: {current_hypo['expected_result']}")

            # 2. PLAN
            logger.info("[PLAN] Planning...")
            plan_resp = self.gemini.generate_plan(current_hypo)
            commands = plan_resp.get("commands", [])
            if not commands:
                logger.warning("[WARN] No commands in plan. Skipping.")
                continue

            # 3. EXECUTE
            logger.info("[EXEC] Executing in Sandbox...")
            execution_log = ""
            success_flag = True
            
            for cmd in commands:
                logger.debug(f"Executing: {cmd}")
                result = self.sandbox.exec_command(cmd)
                log_entry = f"CMD: {cmd}\nEXIT: {result['exit_code']}\nOUT: {result['stdout']}\nERR: {result['stderr']}\n"
                execution_log += log_entry
                logger.info(f"   > {cmd} -> Exit: {result['exit_code']}")
                
                if result['exit_code'] != 0:
                    success_flag = False
            
            # 4. EVALUATE
            logger.info("[EVAL] Evaluating results...")
            eval_resp = self.gemini.evaluate_result(
                hypothesis=current_hypo, 
                result=execution_log, 
                expected=current_hypo['expected_result']
            )
            
            logger.info(f"   Confidence: {eval_resp.get('confidence', 0)}")
            logger.info(f"   Reason: {eval_resp.get('reason', 'N/A')}")

            # Store in memory
            self.memory.add_trial(current_hypo['idea'], commands, execution_log, eval_resp)

            # 5. LEARN or FINISH
            confidence = eval_resp.get("confidence", 0)
            if confidence > 0.8:
                logger.info("[SUCCESS] Mission Accomplished.")
                break
            else:
                logger.info("[FAIL] Failure detected. Learning...")
                learn_resp = self.gemini.learn_from_failure(execution_log)
                if learn_resp:
                    lesson = learn_resp.get("lesson", "")
                    rule = learn_resp.get("rule", "")
                    logger.info(f"   [LESSON]: {lesson}")
                    logger.info(f"   [RULE]: {rule}")
                    self.memory.add_lesson(learn_resp.get("failure_pattern", ""), lesson, rule)
                
                # Tech Rollback / Cleanup
                logger.info("[ROLLBACK] Restarting container...")
                self.docker_ctrl.restart_container()

        logger.info("[END] Mission Ended.")
        # Save both report and memory for next time
        self.memory.save("data/mission_report.json")
        self.memory.save("data/agent_data.json")
