# Bilerek güvensiz yazılmış test örneği. Parola gerçek değildir.
import smtplib

sunucu = smtplib.SMTP_SSL("mail.example.com")
sunucu.login("bilgi@example.com", "ornek-parola")
