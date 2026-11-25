# Templates

"""
Templates are files that contain static data as well as placeholders for dynamic data.
A template is rendered with specific data to produce a final document. 
Flask uses the Jinja template library to render templates.
"""

"""
In Flask, Jinja is configured to autoescape any data that is rendered in HTML templates. 
This means that it's safe to render user input; any characters they've entered that could mess with the HTML, such as < and > will be escaped with safe values that look the same in the browser but don't cause unwanted effects.
"""

"""
Jinja looks and behaves mostly like Python. 
Special delimiters are used to distinguish Jinja syntax from the static data in the template. 
Anything between {{ and }} is an expression that will be output to the final document. 
{% and %} denotes a control flow statement like if and for. 
Unlike Python, blocks are denoted by start and end tags rather than indentation since static text within a block could change indentation.
"""
# The Base Layout
"""
<!doctype html>
<title>{% block title %}{% endblock %} - Flaskr</title>
<link rel="stylesheet" href="{{ url_for('static', filename='style.css') }}">
<nav>
  <h1>Flaskr</h1>
  <ul>
    {% if g.user %}
      <li><span>{{ g.user['username'] }}</span>
      <li><a href="{{ url_for('auth.logout') }}">Log Out</a>
    {% else %}
      <li><a href="{{ url_for('auth.register') }}">Register</a>
      <li><a href="{{ url_for('auth.login') }}">Log In</a>
    {% endif %}
  </ul>
</nav>
<section class="content">
  <header>
    {% block header %}{% endblock %}
  </header>
  {% for message in get_flashed_messages() %}
    <div class="flash">{{ message }}</div>
  {% endfor %}
  {% block content %}{% endblock %}
</section>
"""

"""
g is automatically available in templates. 
Based on if g.user is set (from load_logged_in_user), either the username and a log out link are displayed, or links to register and log in are displayed. url_for() is also automatically available, and is used to generate URLs to views instead of writing them out manually.
"""

"""
There are three blocks defined here that will be overridden in the other templates:

{% block title %} will change the title displayed in the browser's tab and window title.

{% block header %} is similar to title but will change the title displayed on the page.

{% block content %} is where the content of each page goes, such as the login form or a blog post.
"""

"""
{% extends 'base.html' %}

{% block header %}
  <h1>{% block title %}Register{% endblock %}</h1>
{% endblock %}

{% block content %}
  <form method="post">
    <label for="username">Username</label>
    <input name="username" id="username" required>
    <label for="password">Password</label>
    <input type="password" name="password" id="password" required>
    <input type="submit" value="Register">
  </form>
{% endblock %}
"""

"""
{% extends 'base.html' %} tells Jinja that this template should replace the blocks from the base template. All the rendered content must appear inside {% block %} tags that override blocks from the base template.
"""