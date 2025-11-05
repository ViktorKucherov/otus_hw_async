import asyncio
from typing import List, Dict, Any
from models import Base, engine, Session, User, Post
from jsonplaceholder_requests import fetch_users_data, fetch_posts_data


async def create_tables():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


async def add_users_to_db(users_data: List[Dict[str, Any]]):
    async with Session() as session:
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


async def add_posts_to_db(posts_data: List[Dict[str, Any]]):
    async with Session() as session:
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


async def async_main():
    await create_tables()
    
    users_data: List[Dict[str, Any]]
    posts_data: List[Dict[str, Any]]
    users_data, posts_data = await asyncio.gather(
        fetch_users_data(),
        fetch_posts_data(),
    )
    
    await add_users_to_db(users_data)
    await add_posts_to_db(posts_data)
    
    await engine.dispose()


def main():
    asyncio.run(async_main())


if __name__ == "__main__":
    main()
