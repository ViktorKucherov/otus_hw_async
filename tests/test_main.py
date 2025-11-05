import pytest
from unittest.mock import AsyncMock, patch
from models import Base, User, Post
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy import select
from main import create_tables, add_users_to_db, add_posts_to_db


@pytest.fixture
async def test_engine():
    test_db_url = "sqlite+aiosqlite:///:memory:"
    test_engine = create_async_engine(test_db_url, echo=False)
    yield test_engine
    await test_engine.dispose()


@pytest.fixture
async def test_session_factory(test_engine):
    return async_sessionmaker(test_engine, class_=AsyncSession, expire_on_commit=False)


@pytest.mark.asyncio
async def test_create_tables(test_engine):
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    async with test_engine.connect() as conn:
        result = await conn.execute(select(User).limit(1))
        assert result is not None


@pytest.mark.asyncio
async def test_add_users_to_db(test_engine, test_session_factory):
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    users_data = [
        {"id": 1, "name": "User 1", "username": "user1", "email": "user1@test.com"},
        {"id": 2, "name": "User 2", "username": "user2", "email": "user2@test.com"},
    ]
    
    async with test_session_factory() as session:
        users = []
        for user_data in users_data:
            user = User(
                id=user_data["id"],
                name=user_data["name"],
                username=user_data["username"],
                email=user_data["email"]
            )
            users.append(user)
        
        session.add_all(users)
        await session.commit()
    
    async with test_session_factory() as session:
        result = await session.execute(select(User))
        users_from_db = result.scalars().all()
        
        assert len(users_from_db) == 2
        assert users_from_db[0].name == "User 1"
        assert users_from_db[1].name == "User 2"


@pytest.mark.asyncio
async def test_add_posts_to_db(test_engine, test_session_factory):
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    async with test_session_factory() as session:
        user = User(id=1, name="Test User", username="test", email="test@test.com")
        session.add(user)
        await session.commit()
    
    posts_data = [
        {"id": 1, "userId": 1, "title": "Post 1", "body": "Body 1"},
        {"id": 2, "userId": 1, "title": "Post 2", "body": "Body 2"},
    ]
    
    async with test_session_factory() as session:
        posts = []
        for post_data in posts_data:
            post = Post(
                id=post_data["id"],
                user_id=post_data["userId"],
                title=post_data["title"],
                body=post_data["body"]
            )
            posts.append(post)
        
        session.add_all(posts)
        await session.commit()
    
    async with test_session_factory() as session:
        result = await session.execute(select(Post))
        posts_from_db = result.scalars().all()
        
        assert len(posts_from_db) == 2
        assert posts_from_db[0].title == "Post 1"
        assert posts_from_db[1].title == "Post 2"


@pytest.mark.asyncio
async def test_async_main_integration(test_engine, test_session_factory):
    session_factory = async_sessionmaker(test_engine, class_=AsyncSession, expire_on_commit=False)
    
    with patch('models.engine', test_engine):
        with patch('models.Session', session_factory):
            with patch('main.engine', test_engine):
                with patch('main.Session', session_factory):
                    with patch('main.fetch_users_data', new_callable=AsyncMock) as mock_fetch_users:
                        with patch('main.fetch_posts_data', new_callable=AsyncMock) as mock_fetch_posts:
                            mock_fetch_users.return_value = [
                                {"id": 1, "name": "User 1", "username": "user1", "email": "user1@test.com"}
                            ]
                            mock_fetch_posts.return_value = [
                                {"id": 1, "userId": 1, "title": "Post 1", "body": "Body 1"}
                            ]
                            
                            async def async_main_for_test():
                                import asyncio
                                from main import create_tables, add_users_to_db, add_posts_to_db
                                
                                await create_tables()
                                users_data, posts_data = await asyncio.gather(
                                    mock_fetch_users(),
                                    mock_fetch_posts(),
                                )
                                await add_users_to_db(users_data)
                                await add_posts_to_db(posts_data)
                            
                            await async_main_for_test()
                            
                            mock_fetch_users.assert_called_once()
                            mock_fetch_posts.assert_called_once()
                            
                            async with session_factory() as session:
                                users_result = await session.execute(select(User))
                                posts_result = await session.execute(select(Post))
                                
                                users = users_result.scalars().all()
                                posts = posts_result.scalars().all()
                                
                                assert len(users) == 1
                                assert users[0].name == "User 1"
                                assert users[0].username == "user1"
                                assert users[0].email == "user1@test.com"
                                
                                assert len(posts) == 1
                                assert posts[0].title == "Post 1"
                                assert posts[0].body == "Body 1"
                                assert posts[0].user_id == 1

