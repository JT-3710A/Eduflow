import pytest
import numpy as np
from unittest.mock import patch, MagicMock

@patch("backend.services.search_service.FAISSHandler")
@patch("backend.services.search_service.get_embedding")
def test_search_returns_list(mock_embed, MockFAISS):
    mock_embed.return_value = np.zeros(384, dtype=np.float32)
    MockFAISS.return_value.search.return_value = [0, 1, 2]
    from backend.services.search_service import SearchService
    svc = SearchService()
    results = svc.search("machine learning")
    assert isinstance(results, list)
    assert results == [0, 1, 2]

@patch("backend.services.search_service.FAISSHandler")
@patch("backend.services.search_service.get_embedding")
def test_search_empty_index(mock_embed, MockFAISS):
    mock_embed.return_value = np.zeros(384, dtype=np.float32)
    MockFAISS.return_value.search.return_value = []
    from backend.services.search_service import SearchService
    svc = SearchService()
    results = svc.search("no documents")
    assert results == []
