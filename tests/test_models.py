import pytest
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from models import Base, engine, Session, User, Post


@pytest.fixture
async def test_engine():
    test_db_url = "sqlite+aiosqlite:///:memory:"
    test_engine = create_async_engine(test_db_url, echo=False)
    
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    yield test_engine
    await test_engine.dispose()


@pytest.fixture
async def test_session(test_engine):
    session_factory = async_sessionmaker(test_engine, class_=AsyncSession, expire_on_commit=False)
    async with session_factory() as session:
        yield session


@pytest.mark.asyncio
async def test_user_model(test_session):
    user = User(
        id=1,
        name="Test User",
        username="testuser",
        email="test@test.com"
    )
    
    test_session.add(user)
    await test_session.commit()
    await test_session.refresh(user)
    
    assert user.id == 1
    assert user.name == "Test User"
    assert user.username == "testuser"
    assert user.email == "test@test.com"


@pytest.mark.asyncio
async def test_post_model(test_session):
    post = Post(
        id=1,
        user_id=1,
        title="Test Post",
        body="Test body"
    )
    
    test_session.add(post)
    await test_session.commit()
    await test_session.refresh(post)
    
    assert post.id == 1
    assert post.user_id == 1
    assert post.title == "Test Post"
    assert post.body == "Test body"


@pytest.mark.asyncio
async def test_user_post_relationship(test_session):
    user = User(
        id=1,
        name="Test User",
        username="testuser",
        email="test@test.com"
    )
    
    post1 = Post(
        id=1,
        user_id=1,
        title="Post 1",
        body="Body 1"
    )
    
    post2 = Post(
        id=2,
        user_id=1,
        title="Post 2",
        body="Body 2"
    )
    
    test_session.add_all([user, post1, post2])
    await test_session.commit()
    
    result = await test_session.execute(
        select(User).where(User.id == 1).options(selectinload(User.posts))
    )
    user_from_db = result.scalar_one()
    
    assert len(user_from_db.posts) == 2
    assert user_from_db.posts[0].title == "Post 1"
    assert user_from_db.posts[1].title == "Post 2"
    
    result = await test_session.execute(
        select(Post).where(Post.id == 1).options(selectinload(Post.user))
    )
    post_from_db = result.scalar_one()
    
    assert post_from_db.user.id == 1
    assert post_from_db.user.name == "Test User"


def test_models_import():
    assert Base is not None
    assert engine is not None
    assert Session is not None
    assert User is not None
    assert Post is not None

