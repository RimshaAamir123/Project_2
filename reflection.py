
# reflection.py

def reflect_on_error(
    error,
    action,
    action_input,
    retry_count
):

    print("\n========== REFLECTION ==========")

    print("Error:", error)

    print("Failed Action:", action)

    print("Failed Input:", action_input)

    # Stop if retry limit is reached

    if retry_count >= 2:

        print("Reflection: Retry limit reached.")

        return {
            "decision": "stop",
            "reason": "Maximum retries exceeded."
        }

    # Recovery for API 404 error

    if (
        action == "api_tool"
        and "404" in str(error)
    ):

        print(
            "Reflection: Requested post does not exist."
        )

        print(
            "Recovery: Trying sample post ID 1."
        )

        return {
            "decision": "retry",
            "corrected_action": "api_tool",
            "corrected_input": {
                "post_id": 1
            },
            "reason": "Using a valid sample post."
        }

    if action == "math_tool":

        expression = action_input.get("expression", "")

        if "/ 0" in expression or "% 0" in expression:

            return {
                "recovered": True,
                "action": "final",
                "action_input": {
                    "answer": (
                        f"{expression} is undefined "
                        "because division by zero is not allowed."
                    )
                }
            }

    # Retry other errors with same input

    print("Reflection: Retrying the action.")

    return {
        "decision": "retry",
        "corrected_action": action,
        "corrected_input": action_input,
        "reason": "Retrying after an execution error."
    }