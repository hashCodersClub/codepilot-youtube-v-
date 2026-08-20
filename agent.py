from ollama import chat

from prompts import SYSTEM_PROMPT, DEFAULT_USER_PROMPT
from tools import AVAILABLE_TOOLS


# ============================================================
# CONFIGURATION
# ============================================================

MODEL = "qwen3"

MAX_ITERATIONS = 10


# ============================================================
# AGENT
# ============================================================

def run_agent(user_prompt: str) -> None:

    messages = [
        {
            "role": "system",
            "content": SYSTEM_PROMPT,
        },
        {
            "role": "user",
            "content": user_prompt,
        },
    ]

    tests_verified = False

    for iteration in range(MAX_ITERATIONS):

        print()
        print("=" * 60)
        print(
            f"AGENT ITERATION {iteration + 1}"
        )
        print("=" * 60)

        response = chat(
            model=MODEL,
            messages=messages,
            tools=list(
                AVAILABLE_TOOLS.values()
            ),
            think=True,
        )

        messages.append(response.message)

        tool_calls = response.message.tool_calls

        # ====================================================
        # NO TOOL CALLS
        # ====================================================

        if not tool_calls:

            # ------------------------------------------------
            # If the agent has not verified the implementation,
            # don't allow it to finish yet.
            # ------------------------------------------------

            if not tests_verified:

                print()
                print(
                    "⚠️ Agent attempted to finish "
                    "without running verification."
                )

                messages.append(
                    {
                        "role": "user",
                        "content": """
You cannot finish yet.

You have modified or analyzed the project, but you have
not successfully verified the implementation.

Continue working.

You MUST:

1. Inspect the current implementation if necessary.
2. Run the appropriate test suite using run_command.
3. If tests fail, diagnose the failure.
4. Fix the affected code using write_file.
5. Run the tests again.
6. Only finish after verification succeeds.

Do not provide a final answer yet.
""",
                    }
                )

                continue

            # ------------------------------------------------
            # Verified → allow final answer
            # ------------------------------------------------

            print()
            print("=== FINAL ANSWER ===")

            final_answer = (
                response.message.content
                or "Task completed successfully."
            )

            print(final_answer)

            return

        # ====================================================
        # EXECUTE TOOL CALLS
        # ====================================================

        for tool_call in tool_calls:

            function_name = (
                tool_call.function.name
            )

            arguments = (
                tool_call.function.arguments
            )

            print()
            print("=== TOOL CALL ===")
            print(
                f"Tool: {function_name}"
            )
            print(
                f"Arguments: {arguments}"
            )

            function = AVAILABLE_TOOLS.get(
                function_name
            )

            # ------------------------------------------------
            # Unknown tool
            # ------------------------------------------------

            if function is None:

                result = (
                    f"Error: Unknown tool "
                    f"'{function_name}'"
                )

            else:

                try:

                    result = function(
                        **arguments
                    )

                except Exception as error:

                    result = (
                        f"Error executing tool "
                        f"'{function_name}': "
                        f"{error}"
                    )

            print()
            print("=== TOOL RESULT ===")
            print(result)

            # =================================================
            # TRACK TEST VERIFICATION
            # =================================================

            if function_name == "run_command":

                result_text = str(result)

                # Successful pytest execution
                if (
                    "Exit code: 0"
                    in result_text
                    and (
                        "passed"
                        in result_text.lower()
                    )
                ):

                    tests_verified = True

                # A failed command means we are no longer
                # considered successfully verified.
                elif "Exit code: 0" not in result_text:

                    tests_verified = False

            # =================================================
            # SEND TOOL RESULT BACK TO MODEL
            # =================================================

            messages.append(
                {
                    "role": "tool",
                    "tool_name": function_name,
                    "content": str(result),
                }
            )

    # ========================================================
    # MAX ITERATIONS
    # ========================================================

    print()
    print("=" * 60)
    print("⚠️ AGENT STOPPED")
    print("=" * 60)

    print(
        "Maximum agent iterations reached."
    )


# ============================================================
# MAIN
# ============================================================

if __name__ == "__main__":

    run_agent(
        DEFAULT_USER_PROMPT
    )