from flask import Blueprint, request, jsonify
from ..database.models import db, AccidentCase
import ollama
import logging

chat_bp = Blueprint('chat', __name__)

@chat_bp.route('/chat/<int:case_id>', methods=['POST'])
def chat(case_id):
    try:
        case = AccidentCase.query.get_or_404(case_id)
        data = request.get_json()
        
        if not data or 'message' not in data:
            return jsonify({'error': 'Message is required'}), 400

        # Safely build context with fallbacks for missing data
        context_parts = [
            f"Status: {case.status or 'Unknown'}",
            f"Analysis: {case.analysis_result or 'No analysis available'}",
            f"Detected Objects: {getattr(case, 'detection_summary', 'No objects detected')}"
        ]
        
        context = "Accident Analysis Context:\n- " + "\n- ".join(context_parts) + f"\n\nUser Question: {data['message']}"

        response = ollama.chat(
            model='llama3',
            messages=[
                {
                    'role': 'system',
                    'content': 'You are an accident analysis assistant. Answer questions based on the provided context.'
                },
                {
                    'role': 'user',
                    'content': context
                }
            ]
        )

        return jsonify({
            'reply': response['message']['content'],
            'case_id': case_id
        })

    except Exception as e:
        logging.error(f"Chat error for case {case_id}: {str(e)}")
        return jsonify({
            'error': 'Chat processing failed',
            'details': str(e)
        }), 500