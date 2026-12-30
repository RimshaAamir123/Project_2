
# main.py

from agent import ReActAgent

def main():

    print("===================================")
    print(" CUSTOM REACT & REFLECTION ENGINE ")
    print("===================================")

    agent = ReActAgent()

    while True:

        print("\nEnter your question.")

        print("Type 'exit' to close the agent.")

        user_query = input("\nYou: ").strip()

        if user_query.lower() == "exit":

            print("Agent closed.")

            break

        if not user_query:

            print("Please enter a question.")

            continue

        answer = agent.run(user_query)

        print("\nAgent Response:", answer)

if __name__ == "__main__":

    main()