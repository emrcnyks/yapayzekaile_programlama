# Bilerek güvensiz yazılmış test örneği.
import subprocess

adres = input("Ping atılacak adres: ")
subprocess.run("ping " + adres, shell=True)
