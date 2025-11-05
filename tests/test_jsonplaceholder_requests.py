import pytest
from unittest.mock import AsyncMock, patch
from aiohttp import ClientSession
import jsonplaceholder_requests
import aiohttp


@pytest.mark.asyncio
async def test_fetch_json():
    async with aiohttp.ClientSession() as session:
        result = await jsonplaceholder_requests.fetch_json(session, jsonplaceholder_requests.USERS_DATA_URL)
        assert isinstance(result, list)
        if len(result) > 0:
            assert "id" in result[0]
            assert "name" in result[0]


@pytest.mark.asyncio
async def test_fetch_users_data():
    mock_users = [
        {"id": 1, "name": "Test User", "username": "testuser", "email": "test@test.com"}
    ]
    
    with patch('jsonplaceholder_requests.fetch_json', new_callable=AsyncMock) as mock_fetch:
        mock_fetch.return_value = mock_users
        result = await jsonplaceholder_requests.fetch_users_data()
        
        assert result == mock_users
        assert len(result) == 1
        assert result[0]["name"] == "Test User"


@pytest.mark.asyncio
async def test_fetch_posts_data():
    mock_posts = [
        {"id": 1, "userId": 1, "title": "Test Post", "body": "Test body"}
    ]
    
    with patch('jsonplaceholder_requests.fetch_json', new_callable=AsyncMock) as mock_fetch:
        mock_fetch.return_value = mock_posts
        result = await jsonplaceholder_requests.fetch_posts_data()
        
        assert result == mock_posts
        assert len(result) == 1
        assert result[0]["title"] == "Test Post"


def test_urls_defined():
    assert jsonplaceholder_requests.USERS_DATA_URL
    assert jsonplaceholder_requests.POSTS_DATA_URL
    assert "jsonplaceholder.typicode.com" in jsonplaceholder_requests.USERS_DATA_URL
    assert "jsonplaceholder.typicode.com" in jsonplaceholder_requests.POSTS_DATA_URL

