# import os
# import sys
# import time
# from dotenv import load_dotenv
# from google import genai
# import google.genai.errors as genai_errors


# load_dotenv()
# API_KEY = os.getenv("GEMINI_API_KEY")
# PASSWORD = os.getenv("CHATBOT_PASSWORD")


# client = genai.Client(api_key=API_KEY)


# def safe_generate(model: str, user_input: str, retries: int = 5):
#     wait = 3
#     for attempt in range(1, retries + 1):
#         try:
#             return client.models.generate_content(
#                 model=model,
#                 contents=user_input
#             )
#         except genai_errors.ServerError as e:
#             if e.status_code == 503:
#                 print(f"Model overloaded (attempt {attempt}/{retries}). Retrying in {wait}s...")
#                 time.sleep(wait)
#                 wait *= 2
#             else:
#                 raise e
    
#     class Dummy:
#         text = "Sorry, the AI is currently overloaded. Please try again later."
#     return Dummy()


# def safe_chat_send(chat, user_input: str, retries: int = 5):
#     wait = 3
#     for attempt in range(1, retries + 1):
#         try:
#             return chat.send_message(user_input)
#         except genai_errors.ServerError as e:
#             if e.status_code == 503:
#                 print(f"Chat model overloaded (attempt {attempt}/{retries}). Retrying in {wait}s...")
#                 time.sleep(wait)
#                 wait *= 2
#             else:
#                 raise e
#     class Dummy:
#         text = "Sorry, the AI is currently overloaded. Please try again later."
#     return Dummy()


# def is_disaster_related(user_input: str) -> bool:
#     moderation = safe_generate(
#         "gemini-2.5-flash",
#         f"Question: {user_input}\n\nAnswer only YES or NO.\n"
#         f"Is this question related to natural disasters, disaster preparedness, or disaster management?"
#     )
#     decision = moderation.text.strip().lower()
#     return decision.startswith("yes")

# def chatbot():
#     if len(sys.argv) < 3:
#         print("Usage: python chatbot.py <password> <message>")
#         return

#     user_pass = sys.argv[1]
#     user_input = sys.argv[2]

#     if user_pass != PASSWORD:
#         print("Sorry, wrong password.")
#         return

    
#     if not is_disaster_related(user_input):
#         message = (
#             "Sorry, I can only answer questions about natural disasters, "
#             "disaster preparedness, or disaster management.\n\n"
#             "Try asking about:\n"
#             "- How to stay safe during an earthquake?\n"
#             "- What emergency kit should I prepare for floods?\n"
#             "- How is disaster management planned in cities?\n"
#             "- Best practices for cyclone preparedness?"
#         )
#         print(message)
#         return

    
#     global chat
#     if "chat" not in globals():
#         chat = client.chats.create(model="gemini-2.5-flash")

    
#     response = safe_chat_send(chat, user_input)
#     print(response.text)


# if __name__ == "__main__":
#     chatbot()







import os
import sys
import time
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

# Updated to use your Groq environment variable
API_KEY = os.getenv("GROQ_API_KEY") 
PASSWORD = os.getenv("CHATBOT_PASSWORD")

# Initialize the Groq Client
client = Groq(api_key=API_KEY)

def safe_generate(user_input: str, retries: int = 5):
    """Handles standard text completion for moderation using Groq."""
    wait = 3
    for attempt in range(1, retries + 1):
        try:
            # Using Llama 3.3 70B for high-quality responses
            completion = client.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=[{"role": "user", "content": user_input}]
            )
            return completion.choices[0].message.content
        except Exception as e:
            # Handle rate limits (429) or server errors
            if "rate_limit" in str(e).lower() or "overloaded" in str(e).lower():
                print(f"Groq is busy (attempt {attempt}/{retries}). Retrying in {wait}s...")
                time.sleep(wait)
                wait *= 2
            else:
                return f"An error occurred: {str(e)}"
    
    return "Sorry, the AI is currently overloaded. Please try again later."

def is_disaster_related(user_input: str) -> bool:
    """Moderation check using Groq."""
    prompt = (
        f"Question: {user_input}\n\nAnswer only YES or NO.\n"
        f"Is this question related to natural disasters, disaster preparedness, or disaster management?"
    )
    decision = safe_generate(prompt).strip().lower()
    return "yes" in decision

def chatbot():
    if len(sys.argv) < 3:
        print("Usage: python chatbot.py <password> <message>")
        return

    user_pass = sys.argv[1]
    user_input = sys.argv[2]

    # Password security check
    if user_pass != PASSWORD:
        print("Sorry, wrong password.")
        return

    # Discipline check: only allow disaster-related topics
    if not is_disaster_related(user_input):
        message = (
            "Sorry, I can only answer questions about natural disasters, "
            "disaster preparedness, or disaster management.\n\n"
            "Try asking about:\n"
            "- How to stay safe during an earthquake?\n"
            "- What emergency kit should I prepare for floods?\n"
            "- How is disaster management planned in cities?\n"
            "- Best practices for cyclone preparedness?"
        )
        print(message)
        return

    # Generate the actual expert response using Groq
    full_prompt = f"You are a disaster preparedness expert. Provide a concise and helpful response. User says: {user_input}"
    response_text = safe_generate(full_prompt)
    print(response_text)

if __name__ == "__main__":
    chatbot()