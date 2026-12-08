"""
ExpenseBot: the employee support chatbot (Project 3, Part B).

Everything the bot needs lives in this package:

    expensebot/
    ├── __init__.py      init_expensebot(): plugs the bot into the Flask app
    ├── bot.py           the bot: prompt, model call + retry, intents, draft validation
    ├── policy.py        keyword lookup over the Expense Policy (also used by mcp_server.py)
    ├── llm.py           call_llm(): Claude Code (default) or Gemini
    ├── fake_llm.py      offline fake model for --fake
    ├── routes.py        POST /api/v1/chat (Flask blueprint)
    ├── data/            expense_policy.md, chat_reply.schema.json
    └── static/chat.js   the chat panel (builds itself on the employee page)

The host app needs only:

    from expensebot import init_expensebot
    init_expensebot(app, expense_service, use_fake_llm=args.fake)

and one script tag on the employee page:

    <script src="/api/v1/expensebot-static/chat.js"></script>
"""
import os

from expensebot.bot import ExpenseBot
from expensebot.policy import PolicyService

__all__ = ['init_expensebot', 'ExpenseBot', 'PolicyService']


def init_expensebot(app, expense_service, use_fake_llm: bool = False) -> ExpenseBot:
    """Create the bot, register its blueprint, and return it.

    use_fake_llm: True uses the offline fake model (expensebot/fake_llm.py) instead
    of Claude Code. EXPENSEBOT_FAKE=1 does the same.
    """
    use_fake_llm = use_fake_llm or os.getenv('EXPENSEBOT_FAKE') == '1'
    if use_fake_llm:
        from expensebot.fake_llm import fake_llm as llm
    else:
        from expensebot.llm import call_llm as llm
    bot = ExpenseBot(expense_service, PolicyService(), llm=llm)
    bot.model_name = 'fake (offline)' if use_fake_llm else 'Claude Code via call_llm'

    from expensebot.routes import chat_bp
    app.register_blueprint(chat_bp)
    app.extensions['expensebot'] = bot
    return bot
