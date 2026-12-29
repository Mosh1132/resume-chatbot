import re

# Words that could mean the visitor is asking about unfinished or future work.
# Only those questions need the slower AI classifier; everything else is "now".
FUTURE_HINTS = re.compile(
    r"\b(next|upcoming|coming|future|plan\w*|soon|later|drop\w*|making|works|working|building|"
    r"cooking|brewing|current\w*|right now|these days|lately|new\w*|more|else|another|others|"
    r"pipeline|roadmap|releas\w*|launch\w*|unfinished|in progress|on the way|going to|gonna|"
    r"will|yet|ahead)\b",
    re.IGNORECASE,
)


def might_be_about_future(question):
    return bool(FUTURE_HINTS.search(question))
