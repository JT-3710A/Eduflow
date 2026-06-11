import pytest
from unittest.mock import patch, MagicMock
from backend.services.quiz_service import QuizService
from backend.models.exceptions import QuizGenerationError

@patch("backend.services.quiz_service.LMStudioModel")
def test_generate_quiz_success(MockModel):
    MockModel.return_value.generate.return_value = "Q1: What is AI? A) ... Correct: A"
    svc = QuizService()
    result = svc.generate_quiz("Artificial Intelligence", num_questions=1)
    assert "Q1" in result

@patch("backend.services.quiz_service.LMStudioModel")
def test_generate_quiz_raises_on_error(MockModel):
    MockModel.return_value.generate.side_effect = Exception("LM Studio offline")
    svc = QuizService()
    with pytest.raises(QuizGenerationError):
        svc.generate_quiz("Math")
