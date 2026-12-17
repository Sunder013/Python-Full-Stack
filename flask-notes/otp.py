import secrets
import string
#G8hD7b
def genotp():
    otp=''
    for i in range(2):
        otp=otp+secrets.choice(string.ascii_uppercase)+secrets.choice(string.digits)+secrets.choice(string.ascii_lowercase)
    return otp
