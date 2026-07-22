from flask import Flask
from threading import Thread

from replit import db
from pandas import DataFrame as df

app = Flask('')

@app.route('/')
def online():
    return 'Hellow'

@app.route('/ls')
def listing():
	data = df(db['confession'])
	data.columns = ['ID', 'Time', 'Confession']
	return data.to_html()
	

def run():
    app.run(host='0.0.0.0',port=8080)

def keep_alive():
    t = Thread(target=run)
    t.start()