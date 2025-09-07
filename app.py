from flask import Flask, jsonify, request
from random import choice
from pathlib import Path

import sqlite3

BASE_DIR = Path(__file__).parent
path_to_db = BASE_DIR / "store.db"  # <- путь к БД

app = Flask(__name__)

app.json.ensure_ascii = False

@app.route("/quotes/", defaults={'num': None})
@app.route("/quotes/<int:num>")
def quotes(num:int):
    if num or num == 0:
        connection = sqlite3.connect("store.db")
        cursor = connection.cursor()
        cursor.execute(f"SELECT * FROM quotes WHERE id = {num}")
        res = cursor.fetchall()
        cursor.close()
        connection.close()
        if res:    return jsonify({'id': res[0][0], 'author': res[0][1], 'text': res[0][2]}), 200
        return {'Error': f'Quote with id={num} not found'}, 404

    select_quotes = "SELECT * FROM quotes"
    connection = sqlite3.connect("store.db")
    cursor = connection.cursor()
    cursor.execute(select_quotes)
    qts_db= cursor.fetchall()
    cursor.close()
    connection.close()

    keys = ('id', 'author', 'text')
    qts = []
    for qts_db in qts_db:
        qt = dict(zip(keys, qts_db))
        qts.append(qt)

    return jsonify(qts), 200

@app.route("/quotes/count")
def quotes_count():

    connection = sqlite3.connect("store.db")
    cursor = connection.cursor()
    cursor.execute("SELECT id FROM quotes")
    res_db = cursor.fetchall()
    cursor.close()
    connection.close()

    return  jsonify({'count': len(res_db)}), 200

@app.route("/quotes/random")
def quotes_random():

    connection = sqlite3.connect("store.db")
    cursor = connection.cursor()
    cursor.execute("SELECT id FROM quotes")
    cursor.execute(f"SELECT * FROM quotes WHERE id = {((choice(cursor.fetchall()))[0])}")
    res = cursor.fetchall()
    cursor.close()
    connection.close()

    return jsonify({'id': res[0][0], 'author': res[0][1], 'text': res[0][2]}), 200

@app.route("/quotes", methods=['POST'])
def create_quote():
    data = request.json
    auth_req = data.get("author")
    txt_req = data.get("text")

    try:
        connection = sqlite3.connect("store.db")
        cursor = connection.cursor()
        num = cursor.execute("INSERT INTO quotes (author,text) VALUES (?, ?)", (auth_req, txt_req)).lastrowid
        connection.commit()
        cursor.close()
        connection.close()
        return jsonify({'id': num, 'author': auth_req, 'text': txt_req}), 201
    except Exception as e:
        return jsonify({'Error': str(e)}), 400

@app.route("/quotes/", methods=['DELETE'], defaults={'num': None})
@app.route("/quotes/<int:num>", methods=['DELETE'])
def delete_quote(num:int):
    if num or num == 0:
        try:
            connection = sqlite3.connect("store.db")
            cursor = connection.cursor()
            val = cursor.execute(f"DELETE FROM quotes WHERE id = {num}").rowcount
            connection.commit()
            cursor.close()
            connection.close()
            if val >0:
                return jsonify({'Message': f'Quote whit id={num} was deleted.'}), 200
            elif val == 0:
                return {'Error': "DELETE operation failed."}, 400
        except Exception as e:
            return {'Error': str(e)}, 400
    else:
        return jsonify({'Error': 'The request is empty.'}), 400

if __name__ == "__main__":
    app.run(debug=True)
