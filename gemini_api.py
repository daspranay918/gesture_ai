from google import genai
from PIL import Image
import sys

# 🔥 IMPORTANT: use NEW API key from MakerSuite
client = genai.Client(api_key="AIzaSyBtVZm80VoX5F1IFaGXz32Gg1Fh84jfU38")

def solve(image_path, query):
    try:
        img = Image.open(image_path)

        prompt = "Solve this math problem"
        if query.strip():
            prompt = f"Solve this: {query}"

        # ✅ SIMPLE FORMAT (THIS WORKS)
        response = client.models.generate_content(
            model="gemini-flash-latest",
            contents=[prompt, img]
        )

        return response.text

    except Exception as e:
        return f"Error: {str(e)}"


if __name__ == "__main__":
    image_path = sys.argv[1]
    query = sys.argv[2] if len(sys.argv) > 2 else ""
    print(solve(image_path, query))