"""
ExpenseBot chat endpoint (Project 3, CB-1).

POST /api/v1/chat    employee only (same jwt_token cookie as the rest of the app)

Request:  {"message": "1 to 500 characters", "history": [{"role": "user"|"assistant", "content": "..."}]}
          Only the last 6 history messages are used.
Response: 200 {"intent", "reply", "sources", "draft", "missing_fields"}  (expensebot/data/chat_reply.schema.json)
Errors use the app's usual format {"error": "..."}:
          400 bad body, 401 not signed in, 403 not an employee,
          503 the model failed or gave invalid output twice.

The blueprint also serves the chat panel script at /expensebot/static/chat.js.
"""
from flask import Blueprint, request, jsonify, current_app
from api.auth import require_employee_auth, get_current_user   # the host app's login check
from expensebot.bot import ChatRequestError, ExpenseBotUnavailable, validate_chat_request

chat_bp = Blueprint('expensebot', __name__, url_prefix='/api/v1',
                    static_folder='static', static_url_path='/expensebot-static')


@chat_bp.route('/chat', methods=['POST'])
@require_employee_auth
def chat():
    """Send one message to ExpenseBot."""
    try:
        message, history = validate_chat_request(request.get_json(silent=True))
    except ChatRequestError as e:
        return jsonify({'error': str(e)}), 400

    try:
        reply = current_app.extensions['expensebot'].chat(get_current_user().id, message, history)
    except ExpenseBotUnavailable as e:
        current_app.logger.warning('ExpenseBot unavailable: %s', e)
        return jsonify({'error': 'ExpenseBot is unavailable right now. Please try again.'}), 503
    except Exception as e:
        current_app.logger.exception('ExpenseBot failed')
        return jsonify({'error': 'Chat failed', 'details': str(e)}), 500

    return jsonify(reply)
