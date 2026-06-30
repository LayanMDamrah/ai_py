import os
import argparse
from dotenv import load_dotenv
from google import genai
from google.genai import types

from prompts import system_prompt
from call_function import available_functions, call_function


def main():
    load_dotenv()

    api_key = os.environ.get("GEMINI_API_KEY")

    if api_key is None:
        raise RuntimeError(
            "GEMINI_API_KEY not found. Make sure it's set in your .env file."
        )

    parser = argparse.ArgumentParser(description="Chatbot")
    parser.add_argument("user_prompt", type=str, help="User prompt")
    parser.add_argument(
        "--verbose",
        action="store_true",
        help="Enable verbose output",
    )

    args = parser.parse_args()

    client = genai.Client(api_key=api_key)

    if args.verbose:
        print(f"User prompt: {args.user_prompt}")

    messages: list[types.Content] = [
        types.Content(
            role="user",
            parts=[types.Part(text=args.user_prompt)],
        )
    ]

    for _ in range(20):

        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=messages,
            config=types.GenerateContentConfig(
                system_instruction=system_prompt,
                tools=[available_functions],
                temperature=0,
            ),
        )

        usage = response.usage_metadata

        if usage is None:
            raise RuntimeError(
                "Failed to get usage metadata from Gemini response."
            )

        if args.verbose:
            print(f"Prompt tokens: {usage.prompt_token_count}")
            print(f"Response tokens: {usage.candidates_token_count}")

        if response.candidates:
            for candidate in response.candidates:
                messages.append(candidate.content)

        if not response.function_calls:
            print("Final response:")
            print(response.text)
            return

        function_results = []

        for function_call in response.function_calls:

            function_call_result = call_function(
                function_call,
                args.verbose,
            )

            if not function_call_result.parts:
                raise RuntimeError("No parts returned from function.")

            function_response = (
                function_call_result.parts[0].function_response
            )

            if function_response is None:
                raise RuntimeError("Missing function response.")

            if function_response.response is None:
                raise RuntimeError("Missing response data.")

            function_results.append(
                function_call_result.parts[0]
            )

            if args.verbose:
                print(f"-> {function_response.response}")

        messages.append(
            types.Content(
                role="user",
                parts=function_results,
            )
        )

    print("Error: Agent reached maximum iterations.")
    raise SystemExit(1)


if __name__ == "__main__":
    main()