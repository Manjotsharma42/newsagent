"""
PythonAnywhere entry point — runs news fetch and email delivery.
Called by PA's scheduled task (cron).
"""

import sys
import os
import logging

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from config import LOG_LEVEL

logging.basicConfig(
    level=getattr(logging, LOG_LEVEL),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

from news_ai_agent import MultiLanguageNewsAgent

agent = MultiLanguageNewsAgent(provider="newsapi")
count, _ = agent.run(
    category="general",
    delivery_dest="email",
    provider="newsapi",
)
print(f"Done. Processed {count} articles.")
