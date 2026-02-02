from flask import Flask, render_template, request, redirect, url_for, session
import mysql.connector

app = Flask(__name__)
app.secret_key = "super_secret_key"

# Database config
db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="Pratyush2005",
    database="blog_db"
)

# Login Page Route
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        # Get form data
        username = request.form['username']
        password = request.form['password']

        cursor = db.cursor(dictionary=True)
        cursor.execute("SELECT * FROM users WHERE username = %s AND password = %s", (username, password))
        user = cursor.fetchone()
        cursor.close()

        if user:
            session['username'] = user['username']
            return redirect(url_for('home'))
        else:
            return "Invalid login. Please try again."

    return render_template('login.html')

# Register Page Route
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        # Get form data
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']

        cursor = db.cursor()

        # Check if username already exists
        cursor.execute("SELECT * FROM users WHERE username = %s", (username,))
        existing_user = cursor.fetchone()

        if existing_user:
            cursor.close()
            return "Username already taken. Please choose a different one."

        # Insert new user into database
        cursor.execute("INSERT INTO users (username, email, password) VALUES (%s, %s, %s)", (username, email, password))
        db.commit()
        cursor.close()

        return redirect(url_for('login'))

    return render_template('register.html')

# Home Page Route (Shows all blog posts)
@app.route('/')
def home():
    cursor = db.cursor(dictionary=True)
    query = """
        SELECT posts.post_id, posts.title, posts.content, posts.created_at, users.username
        FROM posts
        JOIN users ON posts.username = users.username
        ORDER BY posts.created_at DESC
    """
    cursor.execute(query)
    posts = cursor.fetchall()
    cursor.close()

    return render_template('home.html', posts=posts)

# Create Post Page Route
@app.route('/create_post', methods=['GET', 'POST'])
def create_post():
    if 'username' not in session:
        return redirect(url_for('login'))

    if request.method == 'POST':
        title = request.form['title']
        content = request.form['content']

        cursor = db.cursor()

        # Get logged-in user ID
        cursor.execute("SELECT username FROM users WHERE username = %s", (session['username'],))
        user = cursor.fetchone()

        if not user:
            cursor.close()
            return "User not found."

        username = user[0]

        # Insert new post into database
        cursor.execute("INSERT INTO posts (username, title, content, created_at) VALUES (%s, %s, %s, NOW())",
                       (username, title, content))
        db.commit()
        cursor.close()

        return redirect(url_for('home'))

    return render_template('create_post.html')

# View Single Post Page
@app.route('/post/<int:post_id>')
def view_post(post_id):
    cursor = db.cursor(dictionary=True)

    cursor.execute("SELECT * FROM posts WHERE post_id = %s", (post_id,))
    post = cursor.fetchone()

    if not post:
        cursor.close()
        return "Post not found."

    # Fetch like count
    cursor.execute("SELECT COUNT(*) AS like_count FROM likes WHERE post_id = %s", (post_id,))
    like_count = cursor.fetchone()['like_count']

    # Fetch comments
    cursor.execute("SELECT * FROM comments WHERE post_id = %s ORDER BY created_at DESC", (post_id,))
    comments = cursor.fetchall()
    # Fetch comments with like counts
    cursor.execute("""
    SELECT c.*, 
        (SELECT COUNT(*) FROM likes WHERE comment_id = c.comment_id) AS like_count
    FROM comments c 
    WHERE post_id = %s 
    ORDER BY created_at DESC
""", (post_id,))
    comments = cursor.fetchall()


    cursor.close()

    return render_template('view_post.html', post=post, like_count=like_count, comments=comments)

#Like a post
@app.route('/like_post/<int:post_id>', methods=['POST'])
def like_post(post_id):
    if 'username' not in session:
        return redirect(url_for('login'))

    username = session['username']
    cursor = db.cursor()

    cursor.execute("SELECT * FROM likes WHERE post_id = %s AND username = %s", (post_id, username))
    already_liked = cursor.fetchone()

    if already_liked:
        cursor.close()
        return redirect(url_for('view_post', post_id=post_id, liked='true'))

    cursor.execute("INSERT INTO likes (post_id, username, created_at) VALUES (%s, %s, NOW())", (post_id, username))
    db.commit()
    cursor.close()

    return redirect(url_for('view_post', post_id=post_id))

# Add Comment to Post
@app.route('/add_comment/<int:post_id>', methods=['POST'])
def add_comment(post_id):
    if 'username' not in session:
        return redirect(url_for('login'))

    username = session['username']
    content = request.form['content']

    cursor = db.cursor()
    cursor.execute("INSERT INTO comments (post_id, username, content, created_at) VALUES (%s, %s, %s, NOW())",
                   (post_id, username, content))
    db.commit()
    cursor.close()

    return redirect(url_for('view_post', post_id=post_id))

# User Profile Page
@app.route('/profile/<username>')
def profile(username):
    cursor = db.cursor(dictionary=True)

    # Fetch user's posts
    cursor.execute("SELECT * FROM posts WHERE username = %s ORDER BY created_at DESC", (username,))
    posts = cursor.fetchall()

    # Count likes given
    cursor.execute("SELECT COUNT(*) AS like_count FROM likes WHERE username = %s", (username,))
    like_count = cursor.fetchone()['like_count']

    # Count comments posted
    cursor.execute("SELECT COUNT(*) AS comment_count FROM comments WHERE username = %s", (username,))
    comment_count = cursor.fetchone()['comment_count']

    cursor.close()

    return render_template('profile.html', username=username, posts=posts, like_count=like_count, comment_count=comment_count)

# Report a Post
@app.route('/report_post/<int:post_id>', methods=['POST'])
def report_post(post_id):
    if 'username' not in session:
        return redirect(url_for('login'))

    username = session['username']
    reason = request.form['reason']

    cursor = db.cursor()

    # Insert new report
    cursor.execute("""
        INSERT INTO reports (post_id, username, reason, created_at) 
        VALUES (%s, %s, %s, NOW())
    """, (post_id, username, reason))

    db.commit()

    # Count how many reports this post has
    cursor.execute("SELECT COUNT(*) AS report_count FROM reports WHERE post_id = %s", (post_id,))
    report_count = cursor.fetchone()[0]

    # If reports exceed 10, delete the post and its related data
    if report_count > 10:
        # First, delete related likes and comments
        cursor.execute("DELETE FROM likes WHERE post_id = %s", (post_id,))
        cursor.execute("DELETE FROM comments WHERE post_id = %s", (post_id,))
        cursor.execute("DELETE FROM reports WHERE post_id = %s", (post_id,))
        cursor.execute("DELETE FROM posts WHERE post_id = %s", (post_id,))
        db.commit()
        cursor.close()
        return redirect(url_for('home', post_removed='true'))
        #return "Post was reported too many times and has been removed."

    cursor.close()
    return redirect(url_for('view_post', post_id=post_id))


@app.route('/edit_post/<int:post_id>', methods=['GET', 'POST'])
def edit_post(post_id):
    if 'username' not in session:
        return redirect(url_for('login'))

    cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT * FROM posts WHERE post_id = %s", (post_id,))
    post = cursor.fetchone()

    if post is None:
        return "Post not found", 404

    if session['username'] != post['username']:
        return "Unauthorized", 403

    if request.method == 'POST':
        new_title = request.form['title']
        new_content = request.form['content']

        cursor.execute("UPDATE posts SET title = %s, content = %s WHERE post_id = %s",
                       (new_title, new_content, post_id))
        db.commit()
        cursor.close()

        return redirect(url_for('view_post', post_id=post_id))

    cursor.close()
    return render_template('edit_post.html', post=post)

@app.route('/delete_post/<int:post_id>')
def delete_post(post_id):
    if 'username' not in session:
        return redirect(url_for('login'))

    cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT * FROM posts WHERE post_id = %s", (post_id,))
    post = cursor.fetchone()

    if post is None:
        return "Post not found", 404

    if session['username'] != post['username']:
        return "Unauthorized", 403

    # Delete the post
    #cursor.execute("DELETE FROM posts WHERE post_id = %s", (post_id,))
    cursor.execute("DELETE FROM likes WHERE post_id = %s", (post_id,))
    cursor.execute("DELETE FROM comments WHERE post_id = %s", (post_id,))
    cursor.execute("DELETE FROM reports WHERE post_id = %s", (post_id,))
    cursor.execute("DELETE FROM posts WHERE post_id = %s", (post_id,))
    db.commit()
    cursor.close()

    return redirect(url_for('home'))

@app.route('/search')
def search_posts():
    query = request.args.get('query')

    cursor = db.cursor(dictionary=True)

    # Search posts by title or content
    search_query = f"%{query}%"
    cursor.execute("""
        SELECT posts.*, 
            (SELECT COUNT(*) FROM likes WHERE likes.post_id = posts.post_id) AS like_count,
            (SELECT COUNT(*) FROM comments WHERE comments.post_id = posts.post_id) AS comment_count
        FROM posts 
        WHERE title LIKE %s OR content LIKE %s
        ORDER BY created_at DESC
    """, (search_query, search_query))
    posts = cursor.fetchall()

    # Search users by username
    cursor.execute('SELECT * FROM users WHERE username LIKE %s', (search_query,))
    users = cursor.fetchall()

    cursor.close()

    return render_template('search_results.html', posts=posts, users=users, query=query)

@app.route('/logout')
def logout():
    session.pop('username', None)
    return redirect(url_for('login'))


@app.route('/like_comment/<int:comment_id>', methods=['POST'])
def like_comment(comment_id):
    if 'username' not in session:
        return redirect(url_for('login'))

    username = session['username']
    cursor = db.cursor(dictionary=True)

    # Find post ID from comment (so we can redirect back)
    cursor.execute("SELECT post_id FROM comments WHERE comment_id = %s", (comment_id,))
    result = cursor.fetchone()
    if not result:
        return "Comment not found.", 404

    post_id = result['post_id']

    # Check if already liked
    cursor.execute("SELECT * FROM likes WHERE comment_id = %s AND username = %s", (comment_id, username))
    already_liked = cursor.fetchone()

    if already_liked:
        cursor.close()
        return redirect(url_for('view_post', post_id=post_id, comment_liked='true'))

    # Add like
    cursor.execute("INSERT INTO likes (comment_id, username, created_at) VALUES (%s, %s, NOW())", (comment_id, username))
    db.commit()
    cursor.close()

    return redirect(url_for('view_post', post_id=post_id))

'''
# Home Page (placeholder)
@app.route('/')
def home():
    return "Welcome to the Blogging Platform!"
'''
if __name__ == '__main__':
    app.run(debug=True)
