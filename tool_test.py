from ollama import chat

from tools import list_files


# --------------------------------------------------
# 1. Register our available tools
# --------------------------------------------------

available_tools = {
    "list_files": list_files
}


# --------------------------------------------------
# 2. Start the conversation
# --------------------------------------------------

messages = [
    {
        "role": "user",
        "content": "Inspect my project and tell me what files are present."
    }
]


# --------------------------------------------------
# 3. Ask Qwen3 what to do
# --------------------------------------------------

response = chat(
    model="qwen3",
    messages=messages,
    tools=[list_files],
    think=True,
)


# --------------------------------------------------
# 4. Add Qwen3's response to conversation
# --------------------------------------------------

messages.append(response.message)


print("\n=== QWEN3 TOOL REQUEST ===")

for tool_call in response.message.tool_calls:

    function_name = tool_call.function.name
    arguments = tool_call.function.arguments

    print("Tool:", function_name)
    print("Arguments:", arguments)


    # --------------------------------------------------
    # 5. Find the Python function
    # --------------------------------------------------

    function = available_tools.get(function_name)


    if function is None:

        print("ERROR: Unknown tool")

        continue


    # --------------------------------------------------
    # 6. Execute the tool
    # --------------------------------------------------

    result = function(**arguments)


    print("\n=== TOOL RESULT ===")
    print(result)


    # --------------------------------------------------
    # 7. Send the tool result back to Qwen3
    # --------------------------------------------------

    messages.append(
        {
            "role": "tool",
            "tool_name": function_name,
            "content": str(result),
        }
    )


# --------------------------------------------------
# 8. Ask Qwen3 for the final response
# --------------------------------------------------

final_response = chat(
    model="qwen3",
    messages=messages,
    tools=[list_files],
    think=True,
)


print("\n=== FINAL ANSWER ===")
print(final_response.message.content)