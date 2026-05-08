from flask import Flask
from threading import Thread 

app = flask('')
@app.route('/')
def home():
    return "Hey its me nova Bot"

def run():
    app.run(host = "0.0.0.0", port = 8080 )

def keep_alive():
    t = Thread(target= run )
    t.start 
