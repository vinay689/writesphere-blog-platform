import os
import django
import random
from faker import Faker

# Setup Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'myproject.settings')
django.setup()

from myapp.models import CustomUser, Category, Tag, Post
from django.utils.text import slugify

fake = Faker()

def seed_data():
    print("Seeding data...")

    # Create Categories
    categories = ['Technology', 'Lifestyle', 'Travel', 'Food', 'Business', 'Health']
    cat_objs = []
    for cat in categories:
        obj, created = Category.objects.get_or_create(title=cat)
        cat_objs.append(obj)
    print(f"Created {len(cat_objs)} categories.")

    # Create Tags
    tags = ['Python', 'Django', 'WebDev', 'Modern', 'Design', 'Future', 'Tips']
    tag_objs = []
    for t in tags:
        obj, created = Tag.objects.get_or_create(title=t)
        tag_objs.append(obj)

    # Create Users
    users = []
    for _ in range(5):
        username = fake.user_name()
        if not CustomUser.objects.filter(username=username).exists():
            user = CustomUser.objects.create_user(
                username=username,
                email=fake.email(),
                password='password123',
                first_name=fake.first_name(),
                last_name=fake.last_name(),
                bio=fake.paragraph()
            )
            users.append(user)
    print(f"Created {len(users)} users.")

    # Create Posts
    if not users:
        users = list(CustomUser.objects.all())

    for _ in range(15):
        title = fake.sentence()
        post = Post.objects.create(
            title=title,
            author=random.choice(users),
            category=random.choice(cat_objs),
            content=f"<p>{'</p><p>'.join(fake.paragraphs(nb=5))}</p>",
            is_published=True
        )
        post.tags.add(*random.sample(tag_objs, k=random.randint(1, 3)))
    
    print("Successfully seeded 15 random posts!")

if __name__ == '__main__':
    seed_data()
