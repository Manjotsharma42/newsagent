"""
Multi-language News AI Agent - CLI entry point
"""

import sys
import logging
import argparse

if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')
    sys.stderr.reconfigure(encoding='utf-8')

from config import (
    DEFAULT_NEWS_CATEGORY, SUPPORTED_FORMATS, DEFAULT_OUTPUT_FORMAT,
    NEWS_PROVIDERS, DEFAULT_NEWS_PROVIDER, SCHEDULE_INTERVAL_MINUTES,
    SCHEDULE_TIME, RUN_ON_STARTUP, LOG_LEVEL, SUPPORTED_LANGUAGES,
    EMAIL_RECIPIENTS
)
from news_ai_agent import MultiLanguageNewsAgent, Scheduler

logging.basicConfig(
    level=getattr(logging, LOG_LEVEL),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def main():
    parser = argparse.ArgumentParser(description="Multi-language News AI Agent")
    parser.add_argument("--category", type=str, default=DEFAULT_NEWS_CATEGORY,
                        help=f"News category: general, business, entertainment, health, science, sports, technology")
    parser.add_argument("--run-once", action="store_true", help="Run once instead of scheduling")
    parser.add_argument("--schedule", action="store_true", help="Run with scheduler (interval-based)")
    parser.add_argument("--daily", action="store_true", help="Run daily at SCHEDULE_TIME")
    parser.add_argument("--interactive", action="store_true", help="Run interactive setup")
    parser.add_argument("--languages", type=str, default=None,
                        help="Languages to translate to (comma-separated codes)")
    parser.add_argument("--source", type=str, choices=list(NEWS_PROVIDERS.keys()),
                        default=DEFAULT_NEWS_PROVIDER, help="News source provider")
    parser.add_argument("--delivery", type=str, choices=["console", "file", "email", "database", "webhook"],
                        default="console", help="Delivery destination")
    parser.add_argument("--format", type=str, choices=SUPPORTED_FORMATS, default=DEFAULT_OUTPUT_FORMAT,
                        help="Output format")
    parser.add_argument("--output", type=str, default=None, help="File path for file delivery")
    parser.add_argument("--query", type=str, default=None, help="Keyword search query")
    parser.add_argument("--every-hours", type=int, default=None,
                        help="Run every N hours (sets interval to N*60 minutes)")

    args = parser.parse_args()

    agent = MultiLanguageNewsAgent(provider=args.source)

    if args.run_once:
        count, articles = agent.run(
            category=args.category, output_format=args.format,
            delivery_dest=args.delivery, file_path=args.output,
            provider=args.source, query=args.query
        )
        logger.info(f"Processed {count} articles")

    elif args.every_hours:
        interval = args.every_hours * 60
        logger.info(f"Starting scheduler every {args.every_hours} hour(s)...")
        sched = Scheduler(agent, delivery_dest=args.delivery, output_format=args.format,
                          file_path=args.output, provider=args.source, query=args.query)
        if RUN_ON_STARTUP:
            sched.run_agent()
        sched.schedule_agent(interval_minutes=interval)
        sched.start()

    elif args.daily:
        logger.info(f"Starting daily news agent at {SCHEDULE_TIME}...")
        sched = Scheduler(agent, delivery_dest=args.delivery, output_format=args.format,
                          file_path=args.output, provider=args.source, query=args.query)
        sched.schedule_daily_at(SCHEDULE_TIME)
        if RUN_ON_STARTUP:
            sched.run_agent()
        sched.start()

    elif args.schedule:
        logger.info("Starting news agent with scheduler...")
        sched = Scheduler(agent, delivery_dest=args.delivery, output_format=args.format,
                          file_path=args.output, provider=args.source, query=args.query)
        if RUN_ON_STARTUP:
            sched.run_agent()
        sched.schedule_agent(SCHEDULE_INTERVAL_MINUTES)
        sched.start()

    else:
        parser.print_help()


if __name__ == "__main__":
    main()
