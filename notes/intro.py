from flask import Flask # used to create an application instance
from flask import request # used to get information about a request
from markupsafe import escape  # used to escape html content
from flask import url_for # used to build urls from the function name
from flask import render_template # used to render templates
from werkzeug.utils import secure_filename # used to check files uploaded
from flask import make_response # used to send out responses
from flask import redirect # used or redirects
from flask import jsonify # used for json responses
from flask import session
from flask import flash # used to display flash messages

# Creating a simple app
app = Flask(__name__) # The first argument is the name of the application’s module or package. __name__ is a convenient shortcut for this that is appropriate for most cases

@app.route("/") # We then use the route() decorator to tell Flask what URL should trigger our function.
def index():
    return "<h1>Hello world</h1>"

"""
running the application
flask --app app_name run
This launches a very simple builtin server, which is good enough for testing but probably not what you want to use in production.
Note :  Make sure to not call your application flask.py because this would conflict with Flask itself.
"""

# Debug mode
"""
By enabling debug mode, the server will automatically reload if code changes, and will show an interactive debugger in the browser if an error occurs during a request.
To enable debug mode run
flask --app app_name run --debug
"""

# Html escaping
"""
Any user-provided values rendered in the output must be escaped to protect from injection attacks.
This is done using escape() from the markupsafe module.
"""

@app.route("/user")
def user():
    name = request.args.get("name", "my_app") # collecting query e.g /user?name="jane doe"
    return f"Hello, {escape(name)}!"

# Routing
"""
Use the route() decorator to bind a function to a URL.
"""
@app.route("/route")
def routePage():
    return "This is how a route is registered!"

# Variable rules
@app.route("/greet/<username>")
def greet(username):
    return f"Hello, {escape(username)}!"

# Url building
"""
To build a URL to a specific function, use the url_for() function.
It accepts the name of the function as its first argument and any number of keyword arguments, each corresponding to a variable part of the URL rule
Here we use the test_request_context(), test_request_context() tells Flask to behave as though it’s handling a request even while we use a Python shell. See Context Locals.
"""
with app.test_request_context():
    print(url_for("routePage", route="next")) # /greet?route=next
    print(url_for("greet", username="jane doe")) # /greet/jane%doe

# Http methods
"""
By default, a route only answers to GET requests.
You can use the methods argument of the route() decorator to handle different HTTP methods.
"""
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "GET":
        return "login form"
    else:
        return "logging in"
    
"""You can also separate views for different methods into different functions."""
@app.get('/login')
def login_get():
    return "login form"

@app.post('/login')
def login_post():
    return "logging in"

# Static files
"""
Just create a folder called static in your package or next to your module and it will be available at /static on the application.
"""
url_for("static", filename="index.css")

# Rendering templates
"""
- Generating HTML from within Python is not fun, and actually pretty cumbersome because you have to do the HTML escaping on your own to keep the application secure. 
- Because of that Flask configures the Jinja template engine for you automatically.
- To render a template you can use the render_template() method.
- All you have to do is provide the name of the template and the variables you want to pass to the template engine as keyword arguments
- Note: Flask will look for templates in the templates folder. 
- A template has the ability to opt in/out autoescaping with the {% autoescape %} tag.
- Flask inserts a couple of global functions and helpers into the Jinja context, additionally to the values that are present by default.
- The following global variables are available within Jinja templates by default:
    a. config
    - The current configuration object (flask.Flask.config)
    b. request
    - The current request object (flask.request). This variable is unavailable if the template was rendered without an active request context.
    c. session
    - The current session object (flask.session). This variable is unavailable if the template was rendered without an active request context.
    d. g
    The request-bound object for global variables (flask.g). This variable is unavailable if the template was rendered without an active request context.
    e. url_for()
    - The flask.url_for() function.
    f. get_flashed_messages()
    - The flask.get_flashed_messages() function.        

Sample jinja template
<!doctype html>
<title>Hello from Flask</title>
    {% if person %}
<h1>Hello {{ person }}!</h1>
{% else %}
    <h1>Hello, World!</h1>
{% endif %}

Inside templates you also have access to the config, request, session and g [1] objects as well as the url_for() and get_flashed_messages() functions.
"""

# Auto escaping
"""
There are three ways to accomplish that:
In the Python code, wrap the HTML string in a Markup object before passing it to the template. This is in general the recommended way.
Inside the template, use the |safe filter to explicitly mark a string as safe HTML ({{ myvariable|safe }})
Temporarily disable the autoescape system altogether.

To disable the autoescape system in templates, you can use the {% autoescape %} block:

{% autoescape false %}
    <p>autoescaping is disabled here
    <p>{{ will_not_be_escaped }}
{% endautoescape %}
"""

@app.route('/hello/<name>')
def hello(name=None):
    return render_template('hello.html', person=name)

# Template inheritance

# Request object
"""
Getting request method : request.method
Getting form data : request.form['input_name']
Getting query data : request.args.get('query_name', 'default')
"""

# File uploads
"""
You can handle uploaded files with Flask easily. Just make sure not to forget to set the enctype="multipart/form-data" attribute on your HTML form, otherwise the browser will not transmit your files at all.
Uploaded files are stored in memory or at a temporary location on the filesystem.
You can access those files by looking at the files attribute on the request object.
Each uploaded file is stored in that dictionary. 
Getting file : request.files['the_file']
If you want to know how the file was named on the client before it was uploaded to your application, you can access the filename attribute. However please keep in mind that this value can be forged so never ever trust that value. If you want to use the filename of the client to store the file on the server, pass it through the secure_filename() function that Werkzeug provides for you:
"""
@app.route('/upload', methods=['GET', 'POST'])
def upload_file():
    if request.method == 'POST':
        f = request.files['the_file']
        f.save(f'/var/www/uploads/{secure_filename(f.filename)}')
        
# Cookies
"""
To access cookies you can use the cookies attribute. 
To set cookies you can use the set_cookie method of response objects.
"""        
@app.route("/cookie")
def cookie():
    username = request.cookies.get("cookie_name")
    # Setting cookie
    resp = make_response(render_template("template_name"))
    resp.set_cookie('username', 'the username')
    return resp
    
# Redirecting
@app.route('/')
def index():
    return redirect(url_for('login'))    

# Error page
"""
If you want to customize the error page, you can use the errorhandler() decorator:
"""
@app.errorhandler(404)
def page_not_found(error):
    return render_template('page_not_found.html'), 404

# Api json
"""
A common response format when writing an API is JSON.
"""
dictionary = {
    "username": "jane doe",
    "age": 19
}
@app.route("/dict")
def api():
    meaning = dictionary.get(request.args.get("word"), None)
    return jsonify(meaning)

# Sessions
"""
In addition to the request object there is also a second object called session which allows you to store information specific to a user from one request to the next. 
In order to use sessions you have to set a secret key. 
"""
app.secret_key = b'_5#y2L"F4Q8z\n\xec]/'

# Checking a session
@app.route('/')
def index():
    if 'username' in session:
        return f'Logged in as {session["username"]}'
    return 'You are not logged in'

# Setting a session
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        session['username'] = request.form['username']
        return redirect(url_for('index'))
    
    return '''
        <form method="post">
            <p><input type=text name=username>
            <p><input type=submit value=Login>
        </form>
    '''

# Deleting a session
@app.route('/logout')
def logout():
    # remove the username from the session if it's there
    session.pop('username', None)
    return redirect(url_for('index'))

# How to generate good secret keys
"""
A secret key should be as random as possible. 
Your operating system has ways to generate pretty random data based on a cryptographic random generator. 
Use the following command to quickly generate a value for Flask.secret_key (or SECRET_KEY):
python -c 'import secrets; print(secrets.token_hex())'
'192b9bdd22ab9ed4d12e236c78afcb9a393ec15f71bbf5dc987d54727823bcbf'
"""

# Message Flashing
"""
To flash a message use the flash() method, to get hold of the messages you can use get_flashed_messages() which is also available in the templates. See Message Flashing for a full example.
"""

@app.route('/login', methods=['GET', 'POST'])
def login():
    error = None
    if request.method == 'POST':
        if request.form['username'] != 'admin' or \
                request.form['password'] != 'secret':
            error = 'Invalid credentials'
        else:
            flash('You were successfully logged in')
            return redirect(url_for('index'))
    return render_template('login.html', error=error)

"""
And here is the layout.html template which does the magic:
<!doctype html>
<title>My Application</title>
{% with messages = get_flashed_messages() %}
  {% if messages %}
    <ul class=flashes>
    {% for message in messages %}
      <li>{{ message }}</li>
    {% endfor %}
    </ul>
  {% endif %}
{% endwith %}
{% block body %}{% endblock %}
"""

# Logging
"""
As of Flask 0.3 a logger is pre-configured for you to use.
"""
app.logger.debug('A value for debugging')
app.logger.warning('A warning occurred (%d apples)', 42)
app.logger.error('An error occurred')

# Hooking in WSGI Middleware
"""
To add WSGI middleware to your Flask application, wrap the application's wsgi_app attribute. For example, to apply Werkzeug's ProxyFix middleware for running behind Nginx:
"""

from werkzeug.middleware.proxy_fix import ProxyFix
app.wsgi_app = ProxyFix(app.wsgi_app)
"""
Wrapping app.wsgi_app instead of app means that app still points at your Flask application, not at the middleware, so you can continue to use and configure app directly.
"""

# Factory
"""
The most straightforward way to create a Flask application is to create a global Flask instance directly at the top of your code.
While this is simple and useful in some cases, it can cause some tricky issues as the project grows.
Instead of creating a Flask instance globally, you will create it inside a function. 
This function is known as the application factory. 
Any configuration, registration, and other setup the application needs will happen inside the function, then the application will be returned.
"""