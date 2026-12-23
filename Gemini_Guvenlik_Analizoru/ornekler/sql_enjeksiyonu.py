# Bilerek güvensiz yazılmış test örneği.
import sqlite3

ogrenci_no = input("Öğrenci no: ")
baglanti = sqlite3.connect("okul.db")
print(baglanti.execute(f"SELECT * FROM notlar WHERE no = '{ogrenci_no}'").fetchall())
