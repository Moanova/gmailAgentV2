"""Env vars of the deployed managed agents spam/classification (TSK30):
AGENT_SPAM_ID and AGENT_CLASSIFICATION_ID, set in the app Studio config of the worker module."""

from env._base import BaseEnv


class Env(BaseEnv):
    agent_spam_id: str = ""
    agent_classification_id: str = ""


env = Env()
