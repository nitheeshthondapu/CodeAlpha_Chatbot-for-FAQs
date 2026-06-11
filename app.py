from flask import Flask, render_template, request, jsonify
import mysql.connector

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

app = Flask(__name__)

# ==========================
# DATABASE CONNECTION
# ==========================

db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="Nitheesh@2006",
    database="faq_chatbot"
)

cursor = db.cursor()

# ==========================
# HOME PAGE
# ==========================

@app.route('/')
def home():
    return render_template('index.html')

# ==========================
# CHATBOT API
# ==========================

@app.route('/chat', methods=['POST'])
def chat():

    try:

        data = request.get_json()
        user_question = data['message']

        # Get FAQs from database
        cursor.execute(
            "SELECT question, answer FROM faqs"
        )

        faq_data = cursor.fetchall()

        if len(faq_data) == 0:

            return jsonify({
                "response":
                "No FAQs found in database."
            })

        questions = []
        answers = []

        for row in faq_data:

            questions.append(row[0])
            answers.append(row[1])

        # Add user question
        all_questions = questions + [user_question]

        # Convert text to vectors
        vectorizer = TfidfVectorizer()

        vectors = vectorizer.fit_transform(
            all_questions
        )

        # Similarity Calculation
        similarity = cosine_similarity(
            vectors[-1:],
            vectors[:-1]
        )

        best_match_index = similarity.argmax()

        confidence = similarity[0][best_match_index]

        print("Question:", user_question)
        print("Confidence:", confidence)

        # Threshold Check
        if confidence < 0.2:

            response = """
Sorry, I couldn't find an exact answer.

Try asking about:

• AI
• Machine Learning
• Deep Learning
• NLP
• Python
• Java
• HTML
• CSS
• JavaScript
• Flask
• MySQL
• SQL
• Git
• GitHub
• Cloud Computing
• AWS
• APIs
• Databases
"""

        else:

            response = answers[
                best_match_index
            ]

        # Save Chat History
        cursor.execute(
            """
            INSERT INTO chat_history
            (
                user_question,
                bot_answer
            )
            VALUES (%s,%s)
            """,
            (
                user_question,
                response
            )
        )

        db.commit()

        return jsonify({
            "response": response
        })

    except Exception as e:

        print("ERROR:", str(e))

        return jsonify({
            "response":
            f"Error: {str(e)}"
        })

# ==========================
# HISTORY API
# ==========================

@app.route('/history')
def history():

    cursor.execute(
        """
        SELECT
        user_question,
        bot_answer,
        created_at
        FROM chat_history
        ORDER BY id DESC
        """
    )

    rows = cursor.fetchall()

    history_data = []

    for row in rows:

        history_data.append({

            "question": row[0],
            "answer": row[1],
            "time": str(row[2])

        })

    return jsonify(history_data)

# ==========================
# RUN APP
# ==========================

if __name__ == "__main__":
    app.run(debug=True)