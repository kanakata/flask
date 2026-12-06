from flask import Flask, request, url_for, render_template, jsonify
import json
import os
app = Flask(__name__)
app.config["ROOT"] = os.getcwd()
dictionary = {}
with open(file=os.path.join(app.config['ROOT'], "data", "data.json"), mode='r', encoding='utf-8') as data:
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


# if __name__ == "__main__":
#   app.run(debug=True)