
# tool_parser.py

import json

def parse_action(model_response):

    try:

        data = json.loads(model_response)

        thought = data["thought"]

        action = data["action"]

        action_input = data["action_input"]

        if not isinstance(action, str) or not action.strip():
            raise ValueError("Invalid action name.")

        if not isinstance(action_input, dict):
            raise ValueError("Action input must be a dictionary.")

        return {
            "thought": thought,
            "action": action,
            "action_input": action_input
        }

    except (json.JSONDecodeError, KeyError, TypeError) as e:

        raise ValueError(f"Parsing error: {e}")