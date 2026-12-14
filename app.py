from flask import Flask, render_template,jsonify,request
from dotenv import load_dotenv
import os
from ecommbot.retrieval_gemeration import generation
from ecommbot.ingest import ingestdata


app = Flask(__name__) #creates flask app



vstore = ingestdata("done")
chain = generation(vstore)

@app.route("/")

def index():
    return render_template("chat.html")

@app.route("/get", methods= ["GET", "POST"])

def chat():
    msg = request.form["msg"]
    input = msg
    result = chain.invoke(input)
    print('Response : ', result)
    return str(result)

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)