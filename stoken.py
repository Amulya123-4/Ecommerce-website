from itsdangerous import URLSafeTimedSerializer 
salt='otpverify'
secreat_key='code@123'
def endata(data):
    serializer=URLSafeTimedSerializer(secreat_key)
    return serializer.dumps(data,salt=salt) 
def dndata(data):
    serializer=URLSafeTimedSerializer(secreat_key)
    return serializer.loads(data,salt=salt)