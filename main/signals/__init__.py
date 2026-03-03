"""
🔔 Django Signals - FuckNRoses
Import all signals here to ensure they are registered
"""
# Import user signals (user profile creation)
from . import user_signals  # noqa: F401

# Import moderation signals (change detection)
from . import moderation_signals  # noqa: F401

