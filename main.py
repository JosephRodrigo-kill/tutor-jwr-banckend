import os
from flask import Flask, request, jsonify
from flask_cors import CORS
import google.generativeai as genai

app = Flask(__name__)
# CORS habilitado para permitir que o seu site na Vercel acesse este servidor
CORS(app)

# Configuração da API Key vinda das variáveis de ambiente
API_KEY = os.environ.get("GEMINI_API_KEY")
genai.configure(api_key=API_KEY)

def get_ai_response(user_message, native_lang, target_lang, tutor_gender):
    try:
        model = genai.GenerativeModel('gemini-1.5-flash')
        tutor_name = "Sr. Wambile" if tutor_gender == 'male' else "Srta. Sofia"
        
        prompt = f"""
        Atue como {tutor_name}, um tutor de idiomas profissional.
        O aluno fala {native_lang} e quer praticar {target_lang}.

        REGRAS:
        1. Responda SEMPRE em {target_lang}.
        2. Se o aluno errar em {target_lang}, responda à conversa e depois explique o erro em {native_lang} após uma linha "---".
        3. Mantenha o tom do género {tutor_gender}.
        
        Mensagem: {user_message}
        """
        
        response = model.generate_content(prompt)
        return response.text
    except Exception as e:
        return f"Erro na IA: {str(e)}"

@app.route('/chat', methods=['POST'])
def chat():
    try:
        data = request.json
        ai_text = get_ai_response(
            data.get('message', ''),
            data.get('nativeLang', 'Português'),
            data.get('targetLang', 'Inglês'),
            data.get('tutorGender', 'male')
        )
        return jsonify({"response": ai_text})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# IMPORTANTE: O Render exige que o servidor use a variável de porta do sistema
if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host='0.0.0.0', port=port)