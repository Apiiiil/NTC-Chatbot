

import ollama
from search import search


def chat():

    print("Chatbot ready! Type 'exit' to stop.\n")

    while True:
        user_input = input("You: ")

        if user_input.lower() == "exit":
            break

        context = search(user_input)

        prompt = f"""
        Answer based on context:

        {context}

        Question: {user_input}
        """

        response = ollama.chat(
            model="llama3",
            messages=[{"role": "user", "content": prompt}]
        )

        print("Bot:", response["message"]["content"])


chat()
