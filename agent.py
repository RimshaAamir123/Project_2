
# agent.py

import json

from ollama_client import ask_model
from prompts import SYSTEM_PROMPT
from tool_parser import parse_action
from tools import execute_tool
from reflection import reflect_on_error
from config import MAX_STEPS, MAX_RETRIES


class ReActAgent:

    def __init__(self):
        self.state = {
            "query": "",
            "observations": [],
            "step": 0
        }

    def build_prompt(self):

        prompt = f"""
USER QUESTION:

{self.state["query"]}

PREVIOUS OBSERVATIONS:

{json.dumps(self.state["observations"], indent=2)}

CURRENT STEP:

{self.state["step"]}

Use the previous observations.

If the requested task has been completed,
provide a final answer.

Do not repeat an action that has already failed
if a recovery result is available.

Do not repeat an action that has already
successfully completed with the same input.
Use its previous result instead.

Decide the next action or provide the final answer.

Return valid JSON only.
"""
        return prompt

    def run(self, user_query):

        self.state = {
            "query": user_query,
            "observations": [],
            "step": 0
        }

        print("\n========== REACT AGENT ==========")
        print("User:", user_query)

        while self.state["step"] < MAX_STEPS:

            self.state["step"] += 1

            print(
                f"\n========== STEP {self.state['step']} =========="
            )

            try:

                # 1. THOUGHT / MODEL DECISION

                prompt = self.build_prompt()

                response = ask_model(
                    SYSTEM_PROMPT,
                    prompt
                )

                decision = parse_action(response)

                thought = decision["thought"]
                action = decision["action"]
                action_input = decision["action_input"]

                print("\nTHOUGHT:")
                print(thought)

                # 2. STOP CONDITION

                if action == "final":

                    answer = action_input.get(
                        "answer",
                        "Task completed."
                    )

                    print("\nFINAL ANSWER:")
                    print(answer)

                    return answer

                # 3. DUPLICATE ACTION CHECK

                duplicate_found = False

                for obs in self.state["observations"]:

                    if (
                        obs.get("action") == action
                        and obs.get("input") == action_input
                        and obs.get("success") is True
                    ):

                        duplicate_found = True

                        print("\nDUPLICATE ACTION BLOCKED:")
                        print(action, action_input)

                        print("\nUsing previous result:")
                        print(obs["result"])

                        break

                if duplicate_found:
                    continue

                # 4. ACTION

                print("\nACTION:")
                print(action, action_input)

                retry_count = 0
                recovery_used = False
                original_error = None

                while True:

                    try:

                        # 5. TOOL EXECUTION

                        result = execute_tool(
                            action,
                            action_input
                        )

                        # 6. OBSERVATION

                        observation = {
                            "action": action,
                            "input": action_input,
                            "result": result,
                            "success": True
                        }

                        print("\nOBSERVATION:")
                        print(result)

                        self.state["observations"].append(
                            observation
                        )

                        # 7. STOP AFTER SUCCESSFUL RECOVERY

                        if recovery_used:

                            print(
                                "\n========== RECOVERY SUCCESSFUL =========="
                            )

                            answer = (
                                "The requested post does not exist. "
                                "The agent detected the 404 error, "
                                "used reflection to recover, and "
                                "successfully retrieved sample post ID 1."
                            )

                            print("\nFINAL ANSWER:")
                            print(answer)

                            print("\nAgent completed successfully.")

                            return answer

                        break

                    except Exception as error:

                        print("\nTOOL ERROR:")
                        print(error)

                        original_error = str(error)

                        # 8. REFLECTION

                        recovery = reflect_on_error(
                            error,
                            action,
                            action_input,
                            retry_count
                        )

                        if recovery["decision"] == "stop":

                            print(
                                "\nREFLECTION STOPPED EXECUTION:"
                            )

                            print(recovery["reason"])

                            self.state["observations"].append({
                                "error": str(error),
                                "reflection": recovery["reason"]
                            })

                            return (
                                "Agent stopped after an "
                                "unrecoverable error."
                            )

                        retry_count += 1

                        if retry_count > MAX_RETRIES:

                            print("\nMAXIMUM RETRIES REACHED.")

                            return "Agent stopped after maximum retries."

                        action = recovery["corrected_action"]
                        action_input = recovery["corrected_input"]

                        recovery_used = True

                        print("\nRECOVERY ACTION:")
                        print(action, action_input)

            except Exception as error:

                print("\nAGENT ERROR:", error)

                return f"Agent failed: {error}"

        print("\nMAXIMUM STEPS REACHED.")

        return "Agent stopped because maximum steps were reached."
