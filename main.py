from agent.foundry_agent import ask_assistant

print("=== Wind Turbine Performance Monitoring Assistant ===")
print("Type your question below (or type 'exit' to quit).\n")

while True:
    user_input = input("You: ").strip()

    if user_input.lower() == "exit":
        print("Goodbye!")
        break

    if not user_input:
        continue

    answer = ask_assistant(user_input)
    print(f"\nAssistant:\n{answer}\n")
