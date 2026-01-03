"""
Database seeding script.
Creates sample users and notes for testing and development.
"""
from app import create_app
from models import db, User, Note

def seed_database():
    """
    Seed the database with sample users and notes.
    
    Creates three test users (alice, bob, charlie) with sample notes.
    All users have password: 'password123'
    """
    app = create_app('development')
    
    with app.app_context():
        users = []
        
        # User 1
        user1 = User(username='alice', email='alice@example.com')
        user1.set_password('password123')
        users.append(user1)
        
        # User 2
        user2 = User(username='bob', email='bob@example.com')
        user2.set_password('password123')
        users.append(user2)
        
        # User 3
        user3 = User(username='charlie', email='charlie@example.com')
        user3.set_password('password123')
        users.append(user3)
        
        # Add users to database
        for user in users:
            existing_user = User.query.filter_by(username=user.username).first()
            if not existing_user:
                db.session.add(user)
                print(f"Created user: {user.username}")
        
        db.session.commit()
        
        # Create sample notes for each user
        sample_notes = [
            # Notes for user1 (alice)
            {'user': 'alice', 'title': 'Welcome Note', 'content': 'This is my first note in the productivity app!'},
            {'user': 'alice', 'title': 'Meeting Notes', 'content': 'Important points from today\'s meeting:\n1. Project deadline\n2. Team updates\n3. Next steps'},
            {'user': 'alice', 'title': 'Shopping List', 'content': '- Milk\n- Bread\n- Eggs\n- Coffee'},
            {'user': 'alice', 'title': 'Ideas', 'content': 'Some random ideas I had today...'},
            
            # Notes for user2 (bob)
            {'user': 'bob', 'title': 'Workout Plan', 'content': 'Monday: Cardio\nTuesday: Upper body\nWednesday: Rest\nThursday: Lower body\nFriday: Full body'},
            {'user': 'bob', 'title': 'Recipe Ideas', 'content': 'Need to try making pasta carbonara this weekend.'},
            {'user': 'bob', 'title': 'Book Recommendations', 'content': '1. Clean Code\n2. Design Patterns\n3. System Design'},
            
            # Notes for user3 (charlie)
            {'user': 'charlie', 'title': 'Daily Reflection', 'content': 'Today was a productive day. I learned a lot about Flask APIs.'},
            {'user': 'charlie', 'title': 'Goals for This Week', 'content': '1. Complete the API project\n2. Write documentation\n3. Test all endpoints'},
            {'user': 'charlie', 'title': 'Reminder', 'content': 'Don\'t forget to call mom this weekend!'},
        ]
        
        for note_data in sample_notes:
            user = User.query.filter_by(username=note_data['user']).first()
            if user:
                note = Note(
                    title=note_data['title'],
                    content=note_data['content'],
                    user_id=user.id
                )
                db.session.add(note)
                print(f"Created note '{note.title}' for user {user.username}")
        
        db.session.commit()
        print("\nDatabase seeded successfully!")
        print(f"Created {len(users)} users and {len(sample_notes)} notes")

if __name__ == '__main__':
    seed_database()

