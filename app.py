
import os
import psycopg2
from psycopg2.extras import RealDictCursor
from dotenv import load_dotenv
from flask import Flask, request, redirect, url_for, render_template_string

# Load environment variables
load_dotenv()

app = Flask(__name__)

# PostgreSQL database connection
def get_db_connection():
    database_url = os.getenv("DATABASE_URL")

    if not database_url:
        raise RuntimeError("DATABASE_URL environment variable is missing")

    return psycopg2.connect(database_url, cursor_factory=RealDictCursor)


# Initialize database
def init_db():
    conn = get_db_connection()
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS recipes (
            id SERIAL PRIMARY KEY,
            title VARCHAR(200) NOT NULL,
            description TEXT NOT NULL,
            ingredients TEXT NOT NULL,
            instructions TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    conn.commit()
    cur.close()
    conn.close()


# HTML template
HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Grannies Recipes</title>

    <style>
        * {
            box-sizing: border-box;
        }

        body {
            margin: 0;
            font-family: Georgia, serif;
            background: #fff8ed;
            color: #493526;
        }

        header {
            background: #8b4513;
            color: white;
            text-align: center;
            padding: 35px 20px;
        }

        header h1 {
            font-size: 38px;
            margin: 0;
        }

        header p {
            font-size: 17px;
        }

        .container {
            max-width: 950px;
            margin: 35px auto;
            padding: 20px;
        }

        h2 {
            color: #8b4513;
        }

        .recipe {
            background: white;
            padding: 22px;
            margin-bottom: 20px;
            border-radius: 12px;
            box-shadow: 0 3px 10px #00000012;
        }

        .recipe h3 {
            color: #a0522d;
            margin-top: 0;
        }

        input, textarea {
            width: 100%;
            padding: 12px;
            margin: 8px 0 15px;
            border: 1px solid #d5bda8;
            border-radius: 6px;
            font-family: inherit;
        }

        button {
            background: #8b4513;
            color: white;
            padding: 12px 22px;
            border: none;
            border-radius: 6px;
            cursor: pointer;
        }

        button:hover {
            background: #a0522d;
        }

        .details {
            line-height: 1.7;
            white-space: pre-line;
        }

        a {
            color: #8b4513;
            text-decoration: none;
        }

        footer {
            text-align: center;
            padding: 25px;
            background: #8b4513;
            color: white;
            margin-top: 40px;
        }
    </style>
</head>

<body>

<header>
    <h1>🍲 Grannies Recipes</h1>
    <p>Homemade recipes, timeless flavors, and a little love in every dish.</p>
</header>

<div class="container">

    <h2>Our Family Recipes</h2>

    {% if recipes %}
        {% for recipe in recipes %}
        <div class="recipe">
            <h3>{{ recipe.title }}</h3>
            <p>{{ recipe.description }}</p>
            <a href="{{ url_for('recipe_detail', recipe_id=recipe.id) }}">
                View Full Recipe →
            </a>
        </div>
        {% endfor %}
    {% else %}
        <p>No recipes yet. Add your first family recipe below!</p>
    {% endif %}

    <hr>

    <h2>❤️ Add a New Recipe</h2>

    <form action="{{ url_for('add_recipe') }}" method="POST">

        <label>Recipe Name</label>
        <input type="text" name="title" required>

        <label>Description</label>
        <textarea name="description" rows="2" required></textarea>

        <label>Ingredients</label>
        <textarea name="ingredients" rows="5" required></textarea>

        <label>Cooking Instructions</label>
        <textarea name="instructions" rows="6" required></textarea>

        <button type="submit">Save Recipe</button>

    </form>

</div>

<footer>
    Made with ❤️ at Grannies Recipes
</footer>

</body>
</html>
"""

DETAIL_HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{{ recipe.title }} - Grannies Recipes</title>
    <style>
        body {
            background: #fff8ed;
            color: #493526;
            font-family: Georgia, serif;
            max-width: 850px;
            margin: 40px auto;
            padding: 20px;
            line-height: 1.7;
        }
        h1, h2 { color: #8b4513; }
        .recipe {
            background: white;
            padding: 30px;
            border-radius: 12px;
        }
        .details { white-space: pre-line; }
        a { color: #8b4513; }
    </style>
</head>
<body>
    <div class="recipe">
        <h1>🍲 {{ recipe.title }}</h1>

        <p>{{ recipe.description }}</p>

        <h2>Ingredients</h2>
        <div class="details">{{ recipe.ingredients }}</div>

        <h2>Instructions</h2>
        <div class="details">{{ recipe.instructions }}</div>

        <p><a href="{{ url_for('home') }}">← Back to recipes</a></p>
    </div>
</body>
</html>
"""


# Homepage
@app.route("/")
def home():
    conn = get_db_connection()
    cur = conn.cursor()

    cur.execute("SELECT * FROM recipes ORDER BY created_at DESC")
    recipes = cur.fetchall()

    cur.close()
    conn.close()

    return render_template_string(HTML, recipes=recipes)


# Add a recipe
@app.route("/add", methods=["POST"])
def add_recipe():
    title = request.form.get("title", "").strip()
    description = request.form.get("description", "").strip()
    ingredients = request.form.get("ingredients", "").strip()
    instructions = request.form.get("instructions", "").strip()

    if not all([title, description, ingredients, instructions]):
        return "All recipe fields are required.", 400

    conn = get_db_connection()
    cur = conn.cursor()

    cur.execute("""
        INSERT INTO recipes (title, description, ingredients, instructions)
        VALUES (%s, %s, %s, %s)
    """, (title, description, ingredients, instructions))

    conn.commit()
    cur.close()
    conn.close()

    return redirect(url_for("home"))


# Recipe details
@app.route("/recipe/<int:recipe_id>")
def recipe_detail(recipe_id):
    conn = get_db_connection()
    cur = conn.cursor()

    cur.execute(
        "SELECT * FROM recipes WHERE id = %s",
        (recipe_id,)
    )

    recipe = cur.fetchone()

    cur.close()
    conn.close()

    if recipe is None:
        return "Recipe not found", 404

    return render_template_string(DETAIL_HTML, recipe=recipe)


# Health check
@app.route("/health")
def health():
    return {"status": "healthy", "application": "Grannies Recipes"}


if __name__ == "__main__":
    init_db()
    app.run(
        host="0.0.0.0",
        port=int(os.getenv("PORT", 5000))
    )
