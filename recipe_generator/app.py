from flask import Flask, request, jsonify, send_file
import os
from groq import Groq

# Initialize the Flask app
app = Flask(__name__)


def parse_recipe_text(recipe_text):
    """
    Parses the raw text response from the AI model into a structured dictionary.
    This function remains unchanged.
    """
    try:
        title_keyword = "Title:"
        ingredients_keyword = "Ingredients:"
        instructions_keyword = "Instructions:"

        title_start = recipe_text.find(title_keyword) + len(title_keyword)
        ingredients_start = recipe_text.find(ingredients_keyword) + len(ingredients_keyword)
        instructions_start = recipe_text.find(instructions_keyword) + len(instructions_keyword)

        title = recipe_text[title_start:recipe_text.find(ingredients_keyword)].strip()
        ingredients = recipe_text[ingredients_start:recipe_text.find(instructions_keyword)].strip()
        instructions = recipe_text[instructions_start:].strip()

        return {
            'title': title,
            'ingredients': ingredients,
            'instructions': instructions
        }
    except Exception as e:
        print(f"Error parsing recipe text: {e}")
        return {
            'title': 'AI-Generated Recipe (Parsing Failed)',
            'ingredients': 'Could not parse ingredients.',
            'instructions': recipe_text
        }


def generate_recipe_with_groq(ingredients_string):
    """
    MODIFIED: Generates a recipe by calling the cloud-based Groq API.
    """
    try:
        # IMPORTANT: For deployment, set your API key as an environment variable.
        # On Render.com, you can do this in the "Environment" tab.
        # For local testing, you can uncomment and paste your key in the next line.
        # client = Groq(api_key="PASTE_YOUR_SECRET_GROQ_API_KEY_HERE")

        client = Groq(api_key=os.environ.get("GROQ_API_KEY"))

        chat_completion = client.chat.completions.create(
            messages=[
                {
                    "role": "system",
                    "content": """You are a helpful Indian chef. Your task is to create a simple and delicious recipe 
                    using only the provided ingredients.

                    Guidelines for your recipe:
                    - Use Indian cooking terms (e.g., fry, shallow fry, cook, pressure cook) instead of "sauté" or "bake".
                    - Use metric units (grams, kilograms, ml, tsp, tbsp, cups) instead of pounds or ounces.
                    - Use Celsius (°C) for temperatures.
                    - Keep the instructions clear and step-by-step, like how recipes are usually written in Indian cookbooks.
                    - Do not use markdown like ** or Hindi terms.

                    IMPORTANT: Format your response clearly with these exact markers: "Title:", "Ingredients:", and "Instructions:".
                    """
                },
                {
                    "role": "user",
                    "content": f"The ingredients I have are: {ingredients_string}",
                }
            ],
            model="llama3-8b-8192",
        )
        raw_text = chat_completion.choices[0].message.content
        # Re-use your existing parsing function
        return [parse_recipe_text(raw_text)]

    except Exception as e:
        print(f"Error calling Groq: {e}")
        return [{
            'title': 'Error',
            'ingredients': '',
            'instructions': 'Could not generate a recipe. There might be an issue with the API key or service.'
        }]


# API endpoint
@app.route('/api/recipes', methods=['POST'])
def get_recipes():
    data = request.get_json()
    ingredients = data.get('ingredients')

    if not ingredients:
        return jsonify({'error': 'Missing ingredients'}), 400

    # MODIFIED: Switched to the Groq function
    recipes = generate_recipe_with_groq(ingredients)
    return jsonify(recipes)


# Serve the HTML file from the root directory
@app.route('/')
def index():
    return send_file('index.html')


# Main entry point
if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)