import random
def genotp():
    otp=""
    u_l=[chr(i) for i in range(ord('A'),ord('Z')+1)]
    a_l=[chr(i) for i in range(ord('a'),ord('z')+1)]
    digits=[str(i) for i in range(0,10)]
    otp=otp+random.choice(u_l)+random.choice(a_l)+random.choice(digits)
    return otp
