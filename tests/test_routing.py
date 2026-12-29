import pytest

from resume_chatbot.routing import might_be_about_future


@pytest.mark.parametrize("question", [
    "any more projects on the way?",
    "have any others in the making?",
    "what are you working on next?",
    "anything about to drop?",
    "any new projects coming?",
    "what's next?",
    "are you building anything right now?",
])
def test_future_questions_reach_the_classifier(question):
    assert might_be_about_future(question)


@pytest.mark.parametrize("question", [
    "what are your skills?",
    "where did you study?",
    "how can I contact you?",
    "tell me about your resume chatbot",
    "what projects have you built?",
    "what services do you offer?",
    "hi",
])
def test_ordinary_questions_skip_it(question):
    assert not might_be_about_future(question)
