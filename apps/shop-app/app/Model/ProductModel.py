import sqlite3
from flask import Flask, current_app
class ProductModel():
    def __init__(self, app=Flask):
        self.database=current_app.config['DATABASE']
        pass
    
    def cursor(self):
        connection = sqlite3.connect(self.database)
        c = connection.cursor()
        return c