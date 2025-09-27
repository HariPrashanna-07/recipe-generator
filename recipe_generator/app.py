from flask import Flask, request, jsonify, send_file
import ollama

# Initialize the Flask app
app = Flask(__name__)


def parse_recipe_text(recipe_text):
    """
    Parses the raw text response from the AI model into a structured dictionary.
    """
    try:
        title_keyword = "Title:"
        ingredients_keyword = "Ingredients:"
        instructions_keyword = "Instructions:"

        # Find the start of each section
        title_start = recipe_text.find(title_keyword) + len(title_keyword)
        ingredients_start = recipe_text.find(ingredients_keyword) + len(ingredients_keyword)
        instructions_start = recipe_text.find(instructions_keyword) + len(instructions_keyword)

        # Extract the content for each section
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


def generate_recipe_with_ollama(ingredients_string):
    """
    Generates a recipe by calling the Ollama model and parsing the response.
    """
    prompt = f"""
    You are a helpful chef. Your task is to create a simple and delicious recipe 
    using only the following ingredients: {ingredients_string}.

    Please provide a unique and catchy title for the recipe.
    Then, list the ingredients needed.
    Finally, provide clear, step-by-step instructions.

    IMPORTANT: Format your response clearly with these exact markers: "Title:", "Ingredients:", and "Instructions:".
    """
    try:
        response = ollama.chat(
            model='llama3',  # Make sure this model is running in Ollama
            messages=[{'role': 'user', 'content': prompt}]
        )
        raw_text = response['message']['content']
        parsed_recipe = parse_recipe_text(raw_text)
        return [parsed_recipe]
    except Exception as e:
        print(f"Error calling Ollama: {e}")
        return [{
            'title': 'Error',
            'ingredients': '',
            'instructions': 'Could not generate a recipe. Is the Ollama server running?'
        }]


# API endpoint
@app.route('/api/recipes', methods=['POST'])
def get_recipes():
    data = request.get_json()
    ingredients = data.get('ingredients')

    if not ingredients:
        return jsonify({'error': 'Missing ingredients'}), 400

    recipes = generate_recipe_with_ollama(ingredients)
    return jsonify(recipes)


# Serve the HTML file (no static/templates folder needed)
@app.route('/')
def index():
    return send_file('index.html')


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
