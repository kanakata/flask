from flask import Flask
from flask import request
from flask import url_for
from flask import render_template
from flask import jsonify
import json

app = Flask(__name__)
dictionary = {}
with open(file="./data/data.json", mode='r', encoding='utf-8') as data:
    dictionary = json.loads(data.read())
    
@app.route("/")
def index():
    url_for("static", filename="index.css")
    url_for("static", filename="index.js")
    return render_template("index.html")

@app.route("/dict")
def dictionaryApi():
    meaning = dictionary.get(request.args.get("word"), None)
    return jsonify(meaning)